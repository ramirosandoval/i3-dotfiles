#!/bin/sh
set -eu
if command -v swaylock >/dev/null; then
    exec swaylock -f -c 1e2030
fi
exec loginctl lock-session
