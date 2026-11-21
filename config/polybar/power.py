#!/usr/bin/env python3
"""Power and session menu for Polybar using Rofi with confirmation."""
import fcntl
import os
from pathlib import Path
import subprocess

def logout_command():
    return ['swaymsg', 'exit'] if os.environ.get('SWAYSOCK') else ['i3-msg', 'exit']


ACTIONS = (
    {
        'label': 'Cerrar sesión',
        'prompt': '¿Cerrar sesión?',
        'confirm': 'Sí, cerrar sesión',
        'command': logout_command,
    },
    {
        'label': 'Reiniciar',
        'prompt': '¿Reiniciar el equipo?',
        'confirm': 'Sí, reiniciar',
        'command': ['systemctl', 'reboot'],
    },
    {
        'label': 'Apagar',
        'prompt': '¿Apagar el equipo?',
        'confirm': 'Sí, apagar',
        'command': ['systemctl', 'poweroff'],
    },
)


def choose(labels, title, selected_row=0):
    command = [
        'rofi', '-dmenu', '-i', '-no-custom', '-no-markup-rows', '-no-sort',
        '-format', 'i', '-selected-row', str(selected_row), '-p', title,
    ]
    result = subprocess.run(
        command,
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


def confirm(action):
    return choose(['Cancelar', action['confirm']], action['prompt'], selected_row=0) == 1


def notify(message):
    subprocess.run(['rofi', '-e', message], check=False)


def execute(action):
    command = action['command']() if callable(action['command']) else action['command']
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        message = f'No se pudo ejecutar "{action["label"]}".'
        if detail:
            message += f'\n{detail}'
        notify(message)
        return False
    return True


def main():
    index = choose([action['label'] for action in ACTIONS], 'Energía')
    if index is None:
        return False
    action = ACTIONS[index]
    if not confirm(action):
        return False
    return execute(action)


if __name__ == '__main__':
    lock_dir = Path(os.environ.get('XDG_RUNTIME_DIR', Path.home() / '.cache'))
    lock_dir.mkdir(parents=True, exist_ok=True)
    with (lock_dir / 'polybar-power.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(0)
        try:
            main()
        except (OSError, subprocess.SubprocessError) as error:
            notify(f'Error de energía: {error}')
