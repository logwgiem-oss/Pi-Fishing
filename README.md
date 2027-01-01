# Pi Fishing

A lightweight, offline-friendly fishing game for Raspberry Pi OS. It runs in Chromium and is designed for touchscreen, mouse, and keyboard-friendly desktop use.

## Install

Clone the repository, then:

```sh
cd Pi-Fishing
chmod +x install.sh launch.sh
sudo ./install.sh
```

Open **Pi Fishing** from the desktop **Games** menu. The installer copies the game to `/opt/pi-fishing` and creates a desktop launcher. Chromium is installed only if it is not already available.

## Features

- New Game, Continue, and multiple saved adventures.
- Saves are stored locally in the browser on the Raspberry Pi.
- Tap/click to cast, then tap/click Reel In when a bite appears.
- Catch fish, earn coins, and unlock boats.
- Fish collection book.
- Responsive layout for small touchscreens and larger displays.
- No account or network connection required after installation.

## Notes

Starting a new adventure creates a separate save slot and does not overwrite existing saves. Clearing Chromium site data can remove locally stored saves, so keep a backup if your progress matters.

## Uninstall

```sh
sudo rm -rf /opt/pi-fishing
sudo rm -f /usr/share/applications/pi-fishing.desktop
```
