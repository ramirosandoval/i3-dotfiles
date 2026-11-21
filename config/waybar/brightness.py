#!/usr/bin/env python3
"""Hardware backlight module for Waybar; hides cleanly on desktops without a backlight."""
import json
from pathlib import Path
import subprocess
import sys

BACKLIGHT_ROOT = Path('/sys/class/backlight')


def read_percent(root=BACKLIGHT_ROOT):
    if not root.exists():
        return None
    devices = sorted(p for p in root.iterdir() if (p / 'brightness').exists() and (p / 'max_brightness').exists())
    if not devices:
        return None
    device = devices[0]
    maximum = int((device / 'max_brightness').read_text().strip())
    if maximum <= 0:
        return None
    current = int((device / 'brightness').read_text().strip())
    return max(0, min(100, round(current * 100 / maximum)))


def target(current, action):
    return {'up': min(100, current + 5), 'down': max(5, current - 5), 'reset': 100}[action]


def render(root=BACKLIGHT_ROOT):
    percent = read_percent(root)
    if percent is None:
        return {'text': ''}
    return {'text': f"<span foreground='#8aadf4'>\uf185</span> {percent}%"}


def adjust(action, root=BACKLIGHT_ROOT):
    percent = read_percent(root)
    if percent is None:
        return False
    value = target(percent, action)
    subprocess.run(['brightnessctl', 'set', f'{value}%'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    return True


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    action = args[0] if len(args) == 1 else 'show'
    if action == 'show':
        print(json.dumps(render(), ensure_ascii=False))
    elif action in ('up', 'down', 'reset'):
        adjust(action)
    else:
        raise SystemExit('Use: show, up, down or reset')


if __name__ == '__main__':
    main()
