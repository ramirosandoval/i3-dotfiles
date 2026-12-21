import unittest
from volume import active_sink, command, label, output_name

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


class OutputNameTest(unittest.TestCase):
    def name(self, props, port=None, route_device=0):
        route = {'direction': 'Output', 'device': route_device, 'info': [1, 'port.type', port]}
        return output_name([
            {'id': 48, 'info': {'params': {'Route': [route] if port else []}}},
            {'id': 53, 'info': {'props': {'device.id': 48, 'card.profile.device': 0, **props}}},
        ], 53)

    def test_hdmi_is_the_tv_in_every_profile(self):
        self.assertEqual(self.name({'node.name': HDMI}), 'TV')
        self.assertEqual(self.name({'node.name': 'alsa_output.pci.pro-output-3', 'alsa.id': 'HDMI 0'}), 'TV')
        self.assertEqual(self.name({'node.name': 'other'}, 'hdmi'), 'TV')

    def test_follows_the_connected_port(self):
        self.assertEqual(self.name({'node.name': ANALOG}, 'headphones'), 'AUR')
        self.assertEqual(self.name({'node.name': ANALOG}, 'line'), 'VOL')
        self.assertEqual(self.name({'node.name': ANALOG}, 'headphones', route_device=7), 'VOL')

    def test_bluetooth_and_unknown(self):
        self.assertEqual(self.name({'device.api': 'bluez5'}, 'headset'), 'BT')
        self.assertEqual(output_name([], 53), 'VOL')


class LabelTest(unittest.TestCase):
    def test_volume_names_the_output(self):
        self.assertEqual(label('TV', 'Volume: 0.45\n'), '%{F#8087a2}TV%{F-} 45%')
        self.assertEqual(label('VOL', 'Volume: 0.80\n'), '%{F#8087a2}VOL%{F-} 80%')

    def test_muted_and_unknown(self):
        self.assertEqual(label('TV', 'Volume: 0.45 [MUTED]\n'), '%{F#8087a2}TV%{F-} silencio')
        self.assertEqual(label('VOL', ''), '%{F#8087a2}VOL%{F-} ?')


class CommandTest(unittest.TestCase):
    def test_targets_the_given_sink(self):
        self.assertEqual(command('up', 53), ['wpctl', 'set-volume', '-l', '1.0', '53', '5%+'])
        self.assertEqual(command('down', 53), ['wpctl', 'set-volume', '53', '5%-'])
        self.assertEqual(command('mute', 53), ['wpctl', 'set-mute', '53', 'toggle'])


if __name__ == '__main__':
    unittest.main()
