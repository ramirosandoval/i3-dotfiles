import configparser
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from microphone import icon
from only_when import pomodoro_running, visible

HERE = Path(__file__).parent


class OnlyWhenTest(unittest.TestCase):
    def test_microphone_appears_only_when_muted(self):
        source = 'media.class = "Audio/Source"'
        muted = icon(source, 'Volume: 0.65 [MUTED]')
        self.assertEqual(visible('microphone', muted), muted)
        self.assertEqual(visible('microphone', icon(source, 'Volume: 0.65')), '')
        self.assertEqual(visible('microphone', icon('', '')), '')

    def test_pomodoro_appears_only_while_running(self):
        self.assertEqual(visible('pomodoro', '24:59', True), '24:59')
        self.assertEqual(visible('pomodoro', '25:00', False), '')

    def test_running_state_is_read_from_the_pomodoro_file(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {'POMODORO_STATE_DIR': directory}):
            self.assertFalse(pomodoro_running())
            state = Path(directory) / 'state.json'
            for running in (True, False):
                state.write_text(json.dumps({'running': running}))
                self.assertEqual(pomodoro_running(), running)
            state.write_text('broken')
            self.assertFalse(pomodoro_running())


class BarTest(unittest.TestCase):
    def test_every_listed_module_exists(self):
        parser = configparser.ConfigParser(interpolation=None, strict=True)
        parser.read(HERE / 'config.ini', encoding='utf-8')
        listed = ' '.join(parser['bar/main'][f'modules-{side}'] for side in ('left', 'center', 'right')).split()
        defined = [name.split('/', 1)[1] for name in parser.sections() if name.startswith('module/')]
        self.assertEqual(sorted(listed), sorted(defined))


if __name__ == '__main__':
    unittest.main()
