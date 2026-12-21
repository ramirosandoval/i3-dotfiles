#!/usr/bin/env python3
"""Show and control the volume of the output that is actually playing.

The default sink is not always what you hear: some apps are routed to another
output (e.g. Spotify to the TV over HDMI). The "active" sink is the default one
if it is playing, otherwise the first other sink that is playing, otherwise the
default sink.
"""
import json
import subprocess
import sys

MUTED_COLOR = '#8087a2'
STEP = '5%'


def active_sink(dump):
    """Return (id, node_name) of the sink to control, or None."""
    sinks, default = [], None
    for obj in dump:
        info = obj.get('info') or {}
        props = info.get('props') or {}
        if props.get('media.class') == 'Audio/Sink':
            sinks.append((obj['id'], props.get('node.name'), info.get('state')))
        elif obj.get('type') == 'PipeWire:Interface:Metadata' and (obj.get('props') or {}).get('metadata.name') == 'default':
            for entry in obj.get('metadata') or []:
                if entry.get('key') == 'default.audio.sink':
                    value = entry.get('value')
                    default = value.get('name') if isinstance(value, dict) else None
    if not sinks:
        return None
    running = [sink for sink in sinks if sink[2] == 'running']
    by_default = [sink for sink in sinks if sink[1] == default]
    chosen = ([s for s in running if s[1] == default] or running or by_default or sinks)[0]
    return chosen[0], chosen[1]


def port_type(info):
    pairs = info[1:] if isinstance(info, list) else []
    return dict(zip(pairs[::2], pairs[1::2])).get('port.type', '')


def output_name(dump, sink_id):
    """Name the output by how it is connected, whatever its profile is called."""
    objects = {obj.get('id'): obj.get('info') or {} for obj in dump}
    props = (objects.get(sink_id) or {}).get('props') or {}
    if props.get('device.api') == 'bluez5':
        return 'BT'
    device = objects.get(props.get('device.id')) or {}
    routes = (device.get('params') or {}).get('Route') or []
    ports = {port_type(route.get('info')) for route in routes
             if route.get('direction') == 'Output' and route.get('device') == props.get('card.profile.device')}
    if 'hdmi' in ports or any('hdmi' in str(props.get(key, '')).lower() for key in ('alsa.id', 'node.name')):
        return 'TV'
    if ports & {'headphones', 'headset'}:
        return 'AUR'
    return 'VOL'


def label(output, volume):
    if not volume.startswith('Volume: '):
        level = '?'
    elif '[MUTED]' in volume:
        level = 'silencio'
    else:
        level = f'{round(float(volume.split()[1]) * 100)}%'
    return f'%{{F{MUTED_COLOR}}}{output}%{{F-}} {level}'


def command(action, sink_id):
    target = str(sink_id)
    return {
        'up': ['wpctl', 'set-volume', '-l', '1.0', target, STEP + '+'],
        'down': ['wpctl', 'set-volume', target, STEP + '-'],
        'mute': ['wpctl', 'set-mute', target, 'toggle'],
    }[action]


def run(args):
    return subprocess.check_output(args, text=True, stderr=subprocess.DEVNULL, timeout=2)


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else 'status'
    try:
        dump = json.loads(run(['pw-dump']))
        sink = active_sink(dump)
    except (OSError, ValueError, subprocess.SubprocessError):
        dump, sink = [], None
    if action != 'status':
        if sink is not None:
            subprocess.run(command(action, sink[0]), stderr=subprocess.DEVNULL, timeout=2, check=False)
        return
    volume = ''
    if sink is not None:
        try:
            volume = run(['wpctl', 'get-volume', str(sink[0])])
        except (OSError, subprocess.SubprocessError):
            pass
    print(label(output_name(dump, sink[0]) if sink else 'VOL', volume))


if __name__ == '__main__':
    main()
