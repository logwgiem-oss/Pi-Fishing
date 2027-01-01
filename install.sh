#!/bin/sh
set -eu
APP_NAME="Pi Fishing"
INSTALL_DIR="/opt/pi-fishing"
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
if [ "$(id -u)" -ne 0 ]; then echo "Please run: sudo sh install.sh" >&2; exit 1; fi
if ! command -v chromium-browser >/dev/null 2>&1 && ! command -v chromium >/dev/null 2>&1; then
  apt-get update
  if apt-get install -y chromium; then :; else apt-get install -y chromium-browser; fi
fi
install -d "$INSTALL_DIR" /usr/share/applications
cp -R "$SCRIPT_DIR/index.html" "$SCRIPT_DIR/style.css" "$SCRIPT_DIR/game.js" "$SCRIPT_DIR/launch.sh" "$SCRIPT_DIR/assets" "$INSTALL_DIR/"
chmod 755 "$INSTALL_DIR/launch.sh"\nchmod 644 "$INSTALL_DIR/index.html" "$INSTALL_DIR/style.css" "$INSTALL_DIR/game.js"
cat > /usr/share/applications/pi-fishing.desktop <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Pi Fishing
Comment=Pixel-art fishing adventure
Exec=$INSTALL_DIR/launch.sh
Icon=$INSTALL_DIR/assets/icon.svg
Terminal=false
Categories=Game;ArcadeGame;
StartupNotify=true
EOF
chmod 644 /usr/share/applications/pi-fishing.desktop
echo "Installed Pi Fishing. Find it in the Games section of your desktop menu."
