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

FOREGROUND, MUTED_COLOR = '#cad3f5', '#8087a2'
TV_ICON, SPEAKER_ICON, MUTE_ICON = '', '', ''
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


def label(name, volume):
    if not volume.startswith('Volume: '):
        return f'%{{F{MUTED_COLOR}}}{SPEAKER_ICON} ?%{{F-}}'
    icon = TV_ICON if 'hdmi' in (name or '') else SPEAKER_ICON
    if '[MUTED]' in volume:
        return f'%{{F{MUTED_COLOR}}}{MUTE_ICON} Silencio%{{F-}}'
    percent = round(float(volume.split()[1]) * 100)
    return f'%{{F{FOREGROUND}}}{icon}%{{F-}} {percent}%'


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
        sink = active_sink(json.loads(run(['pw-dump'])))
    except (OSError, ValueError, subprocess.SubprocessError):
        sink = None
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
    print(label(sink[1] if sink else None, volume))


if __name__ == '__main__':
    main()
