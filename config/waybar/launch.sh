#!/bin/sh
set -eu
command -v waybar >/dev/null || exit 0
runtime="${XDG_RUNTIME_DIR:-$HOME/.cache}/waybar"
mkdir -p "$runtime"
exec 9>"$runtime/launch.lock"
flock -x 9
if [ -f "$runtime/main.pid" ]; then
    pid=$(cat "$runtime/main.pid")
    if [ -r "/proc/$pid/comm" ] && [ "$(cat "/proc/$pid/comm")" = waybar ]; then
        kill "$pid" 2>/dev/null || true
        timeout 3 tail --pid="$pid" -f /dev/null || true
    fi
fi
LC_TIME=es_AR.UTF-8 waybar -c "$HOME/.config/waybar/config.jsonc" -s "$HOME/.config/waybar/style.css" >"$runtime/main.log" 2>&1 9>&- &
echo "$!" >"$runtime/main.pid"
