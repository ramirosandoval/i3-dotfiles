#!/usr/bin/env python3
"""Adapt existing Polybar status scripts into Waybar JSON with Pango colors."""
import html
import json
from pathlib import Path
import re
import subprocess
import sys

POLYBAR_COLOR = re.compile(r'%\{F(#[0-9a-fA-F]{6})\}(.*?)%\{F-\}')
POLYBAR_DIR = Path(__file__).resolve().parent.parent / 'polybar'

COMMANDS = {
    'pomodoro': ['pomodoro.py', 'status'],
    'bluetooth': ['bluetooth.py', 'status'],
    'microphone': ['microphone.py'],
    'battery': ['battery.py'],
}


def polybar_to_pango(text):
    escaped = html.escape(text.strip(), quote=False)
    return POLYBAR_COLOR.sub(r'<span foreground="\1">\2</span>', escaped)


def run_module(name, polybar_dir=POLYBAR_DIR):
    if name not in COMMANDS:
        raise ValueError(f'Unknown module: {name}')
    args = COMMANDS[name]
    script = polybar_dir / args[0]
    result = subprocess.run(
        [sys.executable, str(script), *args[1:]],
        capture_output=True,
        text=True,
        timeout=5,
        check=False,
    )
    return {'text': polybar_to_pango(result.stdout)}


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1 or args[0] not in COMMANDS:
        raise SystemExit('Use: pomodoro, bluetooth, microphone or battery')
    print(json.dumps(run_module(args[0]), ensure_ascii=False))


if __name__ == '__main__':
    main()
