import unittest
from volume import active_sink, command, label

ANALOG = 'alsa_output.pci-0000_07_00.6.analog-stereo'
HDMI = 'alsa_output.pci-0000_07_00.1.hdmi-stereo'


def dump(analog_state, hdmi_state, default=ANALOG):
    return [
        {'id': 54, 'info': {'state': analog_state, 'props': {'media.class': 'Audio/Sink', 'node.name': ANALOG}}},
        {'id': 53, 'info': {'state': hdmi_state, 'props': {'media.class': 'Audio/Sink', 'node.name': HDMI}}},
        {'id': 40, 'type': 'PipeWire:Interface:Metadata', 'props': {'metadata.name': 'default'},
         'metadata': [{'key': 'default.audio.sink', 'value': {'name': default}}]},
    ]


class ActiveSinkTest(unittest.TestCase):
    def test_follows_the_output_that_is_playing(self):
        self.assertEqual(active_sink(dump('suspended', 'running')), (53, HDMI))

    def test_prefers_default_when_both_play(self):
        self.assertEqual(active_sink(dump('running', 'running')), (54, ANALOG))

    def test_falls_back_to_default_when_silent(self):
        self.assertEqual(active_sink(dump('suspended', 'idle')), (54, ANALOG))
        self.assertEqual(active_sink(dump('suspended', 'idle', default=HDMI)), (53, HDMI))

    def test_no_sinks(self):
        self.assertIsNone(active_sink([]))


class LabelTest(unittest.TestCase):
    def test_volume_names_the_output(self):
        self.assertEqual(label(HDMI, 'Volume: 0.45\n'), '%{F#8087a2}TV%{F-} 45%')
        self.assertEqual(label(ANALOG, 'Volume: 0.80\n'), '%{F#8087a2}VOL%{F-} 80%')

    def test_muted_and_unknown(self):
        self.assertEqual(label(HDMI, 'Volume: 0.45 [MUTED]\n'), '%{F#8087a2}TV%{F-} silencio')
        self.assertEqual(label(None, ''), '%{F#8087a2}VOL%{F-} ?')


class CommandTest(unittest.TestCase):
    def test_targets_the_given_sink(self):
        self.assertEqual(command('up', 53), ['wpctl', 'set-volume', '-l', '1.0', '53', '5%+'])
        self.assertEqual(command('down', 53), ['wpctl', 'set-volume', '53', '5%-'])
        self.assertEqual(command('mute', 53), ['wpctl', 'set-mute', '53', 'toggle'])


if __name__ == '__main__':
    unittest.main()
