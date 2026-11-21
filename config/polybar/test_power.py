"""Tests for the Polybar power/session menu without touching the real system."""
import configparser
import importlib.util
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).with_name('power.py')
CONFIG = Path(__file__).with_name('config.ini')


class PowerMenuTests(unittest.TestCase):
    def load(self):
        spec = importlib.util.spec_from_file_location('power_menu', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_polybar_config_wires_power_module(self):
        parser = configparser.ConfigParser(interpolation=None, strict=True)
        parser.read(CONFIG, encoding='utf-8')
        modules_right = parser.get('bar/main', 'modules-right').split()
        self.assertIn('power', modules_right)
        self.assertEqual(parser.get('module/power', 'type'), 'custom/text')
        self.assertEqual(parser.get('module/power', 'format'), '\uf011')
        self.assertEqual(parser.get('module/power', 'click-left'), 'python3 ~/.config/polybar/power.py')

    def test_cancel_main_menu_runs_nothing(self):
        module = self.load()
        with patch.object(module, 'choose', return_value=None), patch.object(module, 'execute') as execute:
            self.assertFalse(module.main())
        execute.assert_not_called()

    def test_cancel_confirmation_runs_nothing(self):
        module = self.load()
        for index in range(len(module.ACTIONS)):
            with self.subTest(action=module.ACTIONS[index]['label']):
                with patch.object(module, 'choose', return_value=index), patch.object(module, 'confirm', return_value=False), patch.object(module, 'execute') as execute:
                    self.assertFalse(module.main())
                execute.assert_not_called()

    def test_confirmed_actions_run_expected_commands(self):
        module = self.load()
        expected = [
            (0, ['i3-msg', 'exit']),
            (1, ['systemctl', 'reboot']),
            (2, ['systemctl', 'poweroff']),
        ]
        for index, command in expected:
            with self.subTest(command=command):
                completed = subprocess.CompletedProcess(command, 0, '', '')
                with patch.dict(os.environ, {}, clear=False):
                    os.environ.pop('SWAYSOCK', None)
                    with patch.object(module, 'choose', return_value=index), patch.object(module, 'confirm', return_value=True), patch.object(module.subprocess, 'run', return_value=completed) as run:
                        self.assertTrue(module.main())
                self.assertEqual(run.call_args.args[0], command)

    def test_logout_uses_swaymsg_under_sway(self):
        module = self.load()
        completed = subprocess.CompletedProcess(['swaymsg', 'exit'], 0, '', '')
        with patch.dict(os.environ, {'SWAYSOCK': '/run/user/1000/sway-ipc.sock'}):
            with patch.object(module, 'choose', return_value=0), patch.object(module, 'confirm', return_value=True), patch.object(module.subprocess, 'run', return_value=completed) as run:
                self.assertTrue(module.main())
        self.assertEqual(run.call_args.args[0], ['swaymsg', 'exit'])

    def test_confirmation_defaults_to_cancel_with_safe_rofi_flags(self):
        module = self.load()
        action = module.ACTIONS[2]
        with patch.object(module.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, '0\n', '')) as run:
            self.assertFalse(module.confirm(action))
        command = run.call_args.args[0]
        self.assertIn('-no-custom', command)
        self.assertIn('-no-markup-rows', command)
        self.assertIn('-no-sort', command)
        self.assertEqual(command[command.index('-selected-row') + 1], '0')
        self.assertEqual(run.call_args.kwargs['input'], 'Cancelar\nSí, apagar\n')

        with patch.object(module.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, '1\n', '')):
            self.assertTrue(module.confirm(action))

    def test_failed_command_notifies_user(self):
        module = self.load()
        failed = subprocess.CompletedProcess(['systemctl', 'poweroff'], 1, '', 'Interactive authentication required.')
        with patch.object(module.subprocess, 'run', return_value=failed), patch.object(module, 'notify') as notify:
            self.assertFalse(module.execute(module.ACTIONS[2]))
        notify.assert_called_once()
        self.assertIn('Apagar', notify.call_args.args[0])
        self.assertIn('Interactive authentication required.', notify.call_args.args[0])

    def test_choose_ignores_invalid_or_out_of_range_selection(self):
        module = self.load()
        for completed in (
            subprocess.CompletedProcess([], 1, '', ''),
            subprocess.CompletedProcess([], 0, '99\n', ''),
            subprocess.CompletedProcess([], 0, 'abc\n', ''),
        ):
            with patch.object(module.subprocess, 'run', return_value=completed):
                self.assertIsNone(module.choose(['A', 'B'], 'Test'))


if __name__ == '__main__':
    unittest.main()
