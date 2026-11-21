"""Tests for Sway and Waybar configs, adapters, display selector, brightness and settings menu."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

WAYBAR_DIR = Path(__file__).resolve().parent
SWAY_DIR = WAYBAR_DIR.parent / 'sway'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class WaybarConfigTests(unittest.TestCase):
    def test_config_json_contains_all_expected_modules(self):
        config = json.loads((WAYBAR_DIR / 'config.jsonc').read_text(encoding='utf-8'))
        self.assertEqual(config['modules-left'], ['custom/launcher', 'sway/workspaces', 'sway/mode', 'custom/pomodoro'])
        self.assertEqual(config['modules-center'], ['clock'])
        self.assertEqual(config['modules-right'], [
            'cpu', 'memory', 'network#ethernet', 'network#wifi',
            'custom/display', 'custom/brightness', 'custom/bluetooth',
            'pulseaudio', 'custom/microphone', 'custom/battery',
            'custom/updates', 'custom/settings', 'custom/lock',
            'custom/power', 'tray',
        ])
        self.assertEqual(config['custom/power']['format'], '\uf011')
        self.assertEqual(config['custom/power']['on-click'], 'python3 $HOME/.config/polybar/power.py')
        self.assertEqual(config['clock']['locale'], 'es_AR.UTF-8')

    def test_sway_config_validates_with_sway(self):
        if not shutil.which('sway'):
            self.skipTest('sway not installed')
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as directory:
            home = Path(directory)
            sway_home = home / '.config/sway'
            sway_home.mkdir(parents=True)
            for name in ('config', 'appearance.conf'):
                (sway_home / name).symlink_to(SWAY_DIR / name)
            (sway_home / 'local.conf').touch()
            env = dict(os.environ, HOME=str(home), WLR_BACKENDS='headless', XDG_RUNTIME_DIR=directory)
            result = subprocess.run(['sway', '-C', '-c', str(sway_home / 'config')], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)


class WaybarModulesTests(unittest.TestCase):
    def test_polybar_to_pango_converts_colors_and_escapes_markup(self):
        modules = load('waybar_modules', WAYBAR_DIR / 'modules.py')
        self.assertEqual(
            modules.polybar_to_pango('%{F#a6da95}\uf293%{F-} A&B <1>'),
            '<span foreground="#a6da95">\uf293</span> A&amp;B &lt;1&gt;',
        )
        self.assertEqual(modules.polybar_to_pango(''), '')


class WaybarDisplayTests(unittest.TestCase):
    SAMPLE = [
        {
            'name': 'HDMI-A-1',
            'active': True,
            'current_mode': {'width': 1920, 'height': 1080, 'refresh': 60000},
            'modes': [
                {'width': 1920, 'height': 1080, 'refresh': 60000},
                {'width': 1280, 'height': 720, 'refresh': 60000},
                {'width': 1280, 'height': 720, 'refresh': 50000},
            ],
        },
        {
            'name': 'DP-1',
            'active': False,
            'modes': [{'width': 1920, 'height': 1080, 'refresh': 60000}],
        },
    ]

    def test_parses_active_outputs_and_deduplicates_modes(self):
        display = load('waybar_display', WAYBAR_DIR / 'display.py')
        self.assertEqual(
            display.parse_outputs(self.SAMPLE),
            [{'name': 'HDMI-A-1', 'current': '1920x1080', 'rate': '60', 'modes': ['1920x1080', '1280x720']}],
        )

    def test_cancel_does_not_apply(self):
        display = load('waybar_display', WAYBAR_DIR / 'display.py')
        with patch.object(display, 'query', return_value=self.SAMPLE), patch.object(display, 'choose', return_value=None), patch.object(display, 'apply') as apply:
            display.main()
        apply.assert_not_called()

    def test_unconfirmed_change_reverts_to_previous_mode_and_rate(self):
        display = load('waybar_display', WAYBAR_DIR / 'display.py')
        with patch.object(display, 'query', return_value=self.SAMPLE), patch.object(display, 'choose', return_value=1), patch.object(display, 'confirm', return_value=False), patch.object(display, 'apply') as apply:
            display.main()
        self.assertEqual([call.args for call in apply.call_args_list], [
            ('HDMI-A-1', '1280x720'),
            ('HDMI-A-1', '1920x1080', '60'),
        ])

    def test_confirmed_change_keeps_selected_mode(self):
        display = load('waybar_display', WAYBAR_DIR / 'display.py')
        with patch.object(display, 'query', return_value=self.SAMPLE), patch.object(display, 'choose', return_value=1), patch.object(display, 'confirm', return_value=True), patch.object(display, 'apply') as apply:
            display.main()
        apply.assert_called_once_with('HDMI-A-1', '1280x720')


class WaybarBrightnessTests(unittest.TestCase):
    def test_hides_when_no_backlight_exists(self):
        brightness = load('waybar_brightness', WAYBAR_DIR / 'brightness.py')
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as directory:
            self.assertIsNone(brightness.read_percent(Path(directory)))
            self.assertEqual(brightness.render(Path(directory)), {'text': ''})
            self.assertFalse(brightness.adjust('up', Path(directory)))

    def test_reads_and_adjusts_hardware_backlight(self):
        brightness = load('waybar_brightness', WAYBAR_DIR / 'brightness.py')
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as directory:
            device = Path(directory) / 'intel_backlight'
            device.mkdir()
            (device / 'max_brightness').write_text('200\n')
            (device / 'brightness').write_text('150\n')
            self.assertEqual(brightness.read_percent(Path(directory)), 75)
            self.assertIn('75%', brightness.render(Path(directory))['text'])
            with patch.object(brightness.subprocess, 'run') as run:
                self.assertTrue(brightness.adjust('up', Path(directory)))
                self.assertEqual(run.call_args.args[0], ['brightnessctl', 'set', '80%'])
                self.assertTrue(brightness.adjust('down', Path(directory)))
                self.assertEqual(run.call_args.args[0], ['brightnessctl', 'set', '70%'])
                self.assertTrue(brightness.adjust('reset', Path(directory)))
                self.assertEqual(run.call_args.args[0], ['brightnessctl', 'set', '100%'])


class WaybarSettingsMenuTests(unittest.TestCase):
    def test_settings_routes(self):
        script = WAYBAR_DIR / 'settings.sh'
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as directory:
            root = Path(directory)
            stub = root / 'stub'
            stub.write_text('''#!/bin/sh
if [ "${0##*/}" = rofi ]; then
    [ -n "$CHOICE" ] || exit 1
    printf '%s\\n' "$CHOICE"
else
    printf '%s' "${0##*/}" > "$RESULT"
    [ "$#" -eq 0 ] || printf ' %s' "$@" >> "$RESULT"
fi
''')
            stub.chmod(0o700)
            for command in ('rofi', 'pavucontrol', 'nm-connection-editor', 'nautilus', 'swaymsg', 'xdg-open'):
                (root / command).symlink_to(stub)
            cases = {
                'Audio y micrófono': 'pavucontrol',
                'Conexiones de red': 'nm-connection-editor',
                'Explorar archivos': 'nautilus --new-window',
                'Ventanas sin separación': 'swaymsg gaps inner current set 0; gaps outer current set 0',
                'Ventanas con separación': 'swaymsg gaps inner current set 10; gaps outer current set 4',
                'Editar configuración de Waybar': f'xdg-open {Path.home()}/.config/waybar/config.jsonc',
                '': '',
                'unknown': '',
            }
            result = root / 'result'
            for choice, expected in cases.items():
                with self.subTest(choice=choice):
                    result.unlink(missing_ok=True)
                    env = dict(os.environ, PATH=f'{root}:{os.environ["PATH"]}', CHOICE=choice, RESULT=str(result))
                    subprocess.run(['sh', str(script)], env=env, check=True)
                    self.assertEqual(result.read_text() if result.exists() else '', expected)


if __name__ == '__main__':
    unittest.main()
