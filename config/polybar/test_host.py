import subprocess
import unittest
from unittest.mock import patch

import host


def stream(media_class, **props):
    return {'info': {'props': {'media.class': media_class, **props}}}


def interface(name, address):
    return {'ifname': name, 'addr_info': [{'family': 'inet', 'local': address}]}


class CallTest(unittest.TestCase):
    def test_recording_apps_count_as_a_call(self):
        self.assertTrue(host.in_call([stream('Stream/Input/Audio')]))
        self.assertTrue(host.in_call([stream('Stream/Input/Video')]))

    def test_playback_devices_and_level_meters_do_not(self):
        self.assertFalse(host.in_call([
            stream('Stream/Output/Audio'), stream('Audio/Source'), {'info': None},
            stream('Stream/Input/Audio', **{'stream.monitor': True}),
            stream('Stream/Input/Audio', **{'resample.peaks': True}),
        ]))

    def test_hides_when_it_cannot_tell(self):
        for error in (OSError(), ValueError(), subprocess.TimeoutExpired('pw-dump', 2)):
            with patch.object(host, 'run_json', side_effect=error):
                self.assertTrue(host.recording())


class AddressTest(unittest.TestCase):
    interfaces = [interface('lo', '127.0.0.1'), interface('docker0', '172.17.0.1'),
                  interface('eth0', '192.0.2.10'), interface('wlan0', '192.0.2.20'), interface('tun0', '198.51.100.5')]

    def test_local_network_and_vpn_only(self):
        routes = [{'dev': 'tun0', 'metric': 50}, {'dev': 'wlan0', 'metric': 600}, {'dev': 'eth0', 'metric': 100}]
        self.assertEqual(host.addresses(routes, self.interfaces),
                         [('ip', '', '192.0.2.10'), ('tun0', 'VPN ', '198.51.100.5')])

    def test_offline(self):
        self.assertEqual(host.addresses([], [interface('lo', '127.0.0.1')]), [])


class RenderTest(unittest.TestCase):
    items = [('ip', '', '192.0.2.10')]

    def test_hidden_never_contains_the_data(self):
        text = host.render('someone', self.items, True)
        self.assertNotIn('someone', text)
        self.assertNotIn('192.0.2.10', text)

    def test_every_value_can_be_copied(self):
        text = host.render('someone', self.items, False)
        self.assertIn('host.py copy user:}', text)
        self.assertIn('host.py copy ip:}', text)
        self.assertIn('192.0.2.10', text)

    def test_copies_the_exact_value(self):
        with patch.object(host, 'read_addresses', return_value=self.items), \
                patch.object(host, 'notify') as notify, patch.object(host.subprocess, 'run') as run:
            host.copy('ip')
        self.assertEqual(run.call_args.kwargs['input'], '192.0.2.10')
        self.assertNotIn('192.0.2.10', notify.call_args.args[0])


if __name__ == '__main__':
    unittest.main()
