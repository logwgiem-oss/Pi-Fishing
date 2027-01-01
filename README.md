# Pi Fishing

A small, offline-friendly pixel-inspired fishing adventure for Raspberry Pi OS. Runs in Chromium and supports touch, mouse and keyboard controls.

## Install on Raspberry Pi

```sh
git clone https://github.com/logwgiem-oss/Pi-Fishing.git
cd Pi-Fishing
sudo sh install.sh
```

Open **Pi Fishing** from the desktop **Games** menu. The installer copies the game to `/opt/pi-fishing`, adds a desktop launcher, and installs Chromium if it is missing.

To launch manually from the cloned folder, run `sh launch.sh`.

## Play

- **New Game** creates a separate named save. It never replaces another adventure.
- **Continue** opens the most recently updated save; **Load Game** lets you choose.
- Cast your line and reel in when the status says a fish is biting. Space also casts/reels.
- Fish are worth different amounts of coins. Your catches appear in the Fish Journal.
- Buy boats to unlock new locations, each with its own fish selection.
- Save progress with the Save button. Progress is stored locally in Chromium and works offline.

## Raspberry Pi notes

The layout adapts to small touchscreens and larger displays. Buttons have touch-friendly sizes. The game itself is plain HTML, CSS and JavaScript; no network access or account is required after installation.

Save data is stored in Chromium local storage on the device. Clearing browser/site data or reinstalling the operating system can remove saves, so export/backup your device data before major maintenance.

## Uninstall

```sh
sudo rm -rf /opt/pi-fishing
sudo rm -f /usr/share/applications/pi-fishing.desktop
```

### Artwork assets
The `assets/` folder contains separate transparent SVG sprites for the logo, seated angler, three boats, twelve fish species, three fishing rods, and fishing equipment. The game loads these individually, so the art is not one flattened sheet. The generated reference sheet is not bundled as a single game image.
