#!/bin/sh
set -eu
APP_DIR="/opt/pi-fishing"
cd "$APP_DIR"
exec python3 "$APP_DIR/game.py"
