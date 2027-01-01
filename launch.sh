#!/bin/sh
set -eu
APP_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
URL="file://$APP_DIR/index.html"
if command -v chromium-browser >/dev/null 2>&1; then BROWSER=chromium-browser
elif command -v chromium >/dev/null 2>&1; then BROWSER=chromium
else echo "Chromium is not installed. Run ./install.sh first." >&2; exit 1
fi
exec "$BROWSER" --app="$URL" --kiosk --noerrdialogs --disable-infobars --disable-session-crashed-bubble
