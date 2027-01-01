#!/bin/sh
set -u
APP_DIR="/opt/pi-fishing"
LOG_DIR="${XDG_STATE_HOME:-$HOME/.local/state}/pi-fishing"
mkdir -p "$LOG_DIR"
cd "$APP_DIR" || exit 1
exec /usr/bin/python3 "$APP_DIR/game.py" >> "$LOG_DIR/launch.log" 2>&1
