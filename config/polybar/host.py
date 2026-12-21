#!/usr/bin/env python3
"""Show the user and IP addresses; censor them while any app is recording.

X11 does not tell when the screen is shared, so an app using the microphone (or
capturing audio or video through PipeWire) counts as a call. If that cannot be
checked, the data stays hidden.
"""
import getpass
import json
import os
from pathlib import Path
import subprocess
import sys

MUTED_COLOR = '#8087a2'
HIDDEN = f'%{{F{MUTED_COLOR}}}•••%{{F-}}'
VPN_PREFIXES = ('tun', 'wg', 'ppp', 'tailscale')
SCRIPT = 'python3 ~/.config/polybar/host.py'


def in_call(dump):
    for obj in dump:
        props = (obj.get('info') or {}).get('props') or {}
        meter = props.get('stream.monitor') in (True, 'true') or 'resample.peaks' in props
        if str(props.get('media.class', '')).startswith('Stream/Input/') and not meter:
            return True
    return False


def addresses(routes, interfaces):
    """Return [(key, title, address)] for the local network and each VPN."""
    found = {}
    for interface in interfaces:
        for entry in interface.get('addr_info') or []:
            if entry.get('family') == 'inet':
                found.setdefault(interface['ifname'], entry['local'])
    physical = [route for route in routes if not route['dev'].startswith(VPN_PREFIXES) and route['dev'] in found]
    result = []
    if physical:
        result.append(('ip', '', found[min(physical, key=lambda route: route.get('metric', 0))['dev']]))
    for name, address in found.items():
        if name.startswith(VPN_PREFIXES):
            result.append((name, 'VPN ', address))
    return result


def render(user, items, hidden):
    if hidden:
        return HIDDEN
    parts = [('user', '', user), *items]
    return '  '.join(f'%{{A1:{SCRIPT} copy {key}:}}%{{F{MUTED_COLOR}}}{title}%{{F-}}{value}%{{A}}'
                     for key, title, value in parts)


def run_json(*command):
    return json.loads(subprocess.check_output(command, text=True, stderr=subprocess.DEVNULL, timeout=2))


def read_addresses():
    try:
        return addresses(run_json('ip', '-j', '-4', 'route', 'show', 'default'), run_json('ip', '-j', '-4', 'addr'))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return []


def recording():
    try:
        return in_call(run_json('pw-dump'))
    except (OSError, ValueError, AttributeError, subprocess.SubprocessError):
        return True


def notify(message):
    try:
        subprocess.run(['gdbus', 'call', '--session', '--dest', 'org.freedesktop.Notifications',
                        '--object-path', '/org/freedesktop/Notifications',
                        '--method', 'org.freedesktop.Notifications.Notify',
                        'Polybar', '0', 'edit-copy', message, '', '[]', '{}', '2000'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3, check=False)
    except (OSError, subprocess.SubprocessError):
        pass


def copy(key):
    values = {'user': getpass.getuser(), **{name: value for name, title, value in read_addresses()}}
    if key not in values:
        return
    try:
        subprocess.run(['xclip', '-selection', 'clipboard'], input=values[key], text=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3, check=True)
    except (OSError, subprocess.SubprocessError):
        notify('No se pudo copiar. ¿Está instalado xclip?')
        return
    notify('Usuario copiado' if key == 'user' else 'IP copiada')


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else 'status'
    flag = Path(os.environ.get('XDG_RUNTIME_DIR', str(Path.home() / '.cache'))) / 'polybar/host-hidden'
    if action == 'copy' and len(sys.argv) == 3:
        copy(sys.argv[2])
    elif action == 'toggle':
        if flag.exists():
            flag.unlink()
        else:
            flag.parent.mkdir(parents=True, exist_ok=True)
            flag.touch()
    elif action == 'status':
        hidden = flag.exists() or recording()
        print(render(getpass.getuser(), [] if hidden else read_addresses(), hidden))
    else:
        raise SystemExit('Use: status, toggle, copy <user|ip|interface>')


if __name__ == '__main__':
    main()
