#!/usr/bin/env python3
"""Select an advertised Sway output resolution; revert if not confirmed in 15 seconds."""
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys


def query():
    output = subprocess.check_output(
        ['swaymsg', '-t', 'get_outputs'],
        env={**os.environ, 'LC_ALL': 'C'},
        text=True,
        timeout=5,
    )
    return json.loads(output)


def format_refresh(refresh_mhz):
    if not refresh_mhz:
        return None
    return f'{refresh_mhz / 1000:.3f}'.rstrip('0').rstrip('.')


def parse_outputs(data):
    outputs = []
    for item in data:
        if not item.get('active'):
            continue
        current_mode = item.get('current_mode') or {}
        if not current_mode.get('width') or not current_mode.get('height'):
            continue
        current = f"{current_mode['width']}x{current_mode['height']}"
        rate = format_refresh(current_mode.get('refresh'))
        modes = []
        for mode in item.get('modes') or []:
            if mode.get('width') and mode.get('height'):
                label = f"{mode['width']}x{mode['height']}"
                if label not in modes:
                    modes.append(label)
        if modes:
            outputs.append(dict(name=item['name'], current=current, rate=rate, modes=modes))
    return outputs


def choose(labels, title):
    result = subprocess.run(
        ['rofi', '-dmenu', '-i', '-no-custom', '-format', 'i', '-p', title],
        input='\n'.join(labels) + '\n',
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0 and result.stdout.strip().isdigit():
        index = int(result.stdout.strip())
        if 0 <= index < len(labels):
            return index
    return None


def apply(output, mode, rate=None):
    target = f'{mode}@{rate}Hz' if rate else mode
    subprocess.run(
        ['swaymsg', 'output', output, 'mode', target],
        capture_output=True,
        text=True,
        timeout=8,
        check=True,
    )


def confirm():
    try:
        result = subprocess.run(
            [
                'rofi', '-dmenu', '-no-custom', '-format', 'i',
                '-p', 'Resolución',
                '-mesg', '¿Conservar el cambio? Se revierte en 15 segundos.',
            ],
            input='Conservar\nRevertir\n',
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        return result.returncode == 0 and result.stdout.strip() == '0'
    except subprocess.TimeoutExpired:
        return False


def main():
    outputs = parse_outputs(query())
    if not outputs:
        return
    index = choose([o['name'] for o in outputs], 'Pantalla') if len(outputs) > 1 else 0
    if index is None:
        return
    output = outputs[index]
    labels = [mode + (' · actual' if mode == output['current'] else '') for mode in output['modes']]
    index = choose(labels, 'Resolución')
    if index is None or output['modes'][index] == output['current']:
        return
    fresh = next((o for o in parse_outputs(query()) if o['name'] == output['name']), None)
    if not fresh or output['modes'][index] not in fresh['modes']:
        return
    try:
        apply(output['name'], output['modes'][index])
        keep = confirm()
    except (OSError, subprocess.SubprocessError):
        apply(output['name'], fresh['current'], fresh['rate'])
        raise
    if not keep:
        apply(output['name'], fresh['current'], fresh['rate'])


if __name__ == '__main__':
    lock_dir = Path(os.environ.get('XDG_RUNTIME_DIR', Path.home() / '.cache'))
    lock_dir.mkdir(parents=True, exist_ok=True)
    with (lock_dir / 'waybar-display.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(0)
        try:
            main()
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            print(f'No se pudo cambiar la resolución: {error}', file=sys.stderr)
