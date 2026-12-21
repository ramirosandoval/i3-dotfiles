#!/bin/sh
set -eu
command -v polybar >/dev/null
# Local overrides are user-owned and are never tracked in this repository.
if [ -f "$HOME/.config/polybar/local.env" ]; then
    . "$HOME/.config/polybar/local.env"
fi
export BRIGHTNESS_OUTPUT
runtime="${XDG_RUNTIME_DIR:-$HOME/.cache}/polybar"
mkdir -p "$runtime"
exec 9>"$runtime/launch.lock"
flock -x 9
if [ -f "$runtime/main.pid" ]; then
    pid=$(cat "$runtime/main.pid")
    if [ -r "/proc/$pid/comm" ] && [ "$(cat "/proc/$pid/comm")" = polybar ]; then
        kill "$pid" 2>/dev/null || true
        if ! timeout 3 tail --pid="$pid" -f /dev/null; then
            kill -KILL "$pid" 2>/dev/null || true
            timeout 3 tail --pid="$pid" -f /dev/null || true
        fi
    fi
fi
polybar --reload --config="$HOME/.config/polybar/config.ini" main >"$runtime/main.log" 2>&1 9>&- &
echo "$!" >"$runtime/main.pid"
python3 "$HOME/.config/polybar/tray_keeper.py" >"$runtime/tray-keeper.log" 2>&1 9>&- &
