#!/bin/sh
set -eu
INSTALL_DIR="/opt/pi-fishing"
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
if [ "$(id -u)" -ne 0 ]; then echo "Please run: sudo sh install.sh" >&2; exit 1; fi
apt-get update
apt-get install -y python3 python3-pygame
install -d "$INSTALL_DIR" /usr/share/applications
cp -R "$SCRIPT_DIR/game.py" "$SCRIPT_DIR/assets" "$INSTALL_DIR/"
install -m 755 "$SCRIPT_DIR/launch.sh" "$INSTALL_DIR/launch.sh"
chmod 755 "$INSTALL_DIR/game.py"
cat > /usr/share/applications/pi-fishing.desktop <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Pi Fishing
Comment=Native pixel-art fishing adventure
Exec=$INSTALL_DIR/launch.sh
Path=$INSTALL_DIR
Icon=$INSTALL_DIR/assets/logo.png
Terminal=false
Categories=Game;ArcadeGame;
StartupNotify=true
EOF
chmod 644 /usr/share/applications/pi-fishing.desktop
echo "Installed native Pi Fishing. Find it in the Games menu."
