#!/usr/bin/env python3
"""Show a module only when it matters: a running Pomodoro or a muted microphone."""
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def pomodoro_running():
    directory = Path(os.environ.get('POMODORO_STATE_DIR', str(Path.home() / '.local/state/polybar-pomodoro')))
    try:
        return json.loads((directory / 'state.json').read_text()).get('running') is True
    except (OSError, ValueError, AttributeError):
        return False


def visible(module, output, running=False):
    if module == 'pomodoro':
        return output if running else ''
    return output if '#ed8796' in output else ''


def main():
    module = sys.argv[1] if len(sys.argv) == 2 else ''
    commands = {'pomodoro': ['pomodoro.py', 'status'], 'microphone': ['microphone.py']}
    if module not in commands:
        raise SystemExit('Use: pomodoro, microphone')
    script, *arguments = commands[module]
    result = subprocess.run([sys.executable, str(HERE / script), *arguments],
                            stdout=subprocess.PIPE, text=True, check=False)
    print(visible(module, result.stdout.strip(), module == 'pomodoro' and pomodoro_running()))


if __name__ == '__main__':
    main()
