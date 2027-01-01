# Pi Fishing

Pi Fishing is a **native Python/Pygame desktop game** for Raspberry Pi OS. It does not use Chromium, a browser, HTML or a web server. It runs offline and supports touchscreen, mouse and keyboard input.

## First installation

Open Terminal and run:

```sh
git clone https://github.com/logwgiem-oss/Pi-Fishing.git
cd Pi-Fishing
sudo sh install.sh
```

Then open **Games → Pi Fishing** from the Raspberry Pi desktop menu.

The installer installs Python 3 and Pygame, copies the game and artwork to `/opt/pi-fishing`, and creates a native desktop launcher.

## Controls

- Touch or click the on-screen buttons.
- Space casts the line; Space again reels in when a fish bites.
- Escape returns to the menu or closes an open panel.

## Save data

Save data is stored locally in `~/.local/share/pi-fishing/saves.json`.

## Updating

From the cloned repository folder:

```sh
git pull
sudo sh install.sh
```

The installer updates the native game and artwork. Save data is kept in your home folder.

## Uninstall

```sh
sudo rm -rf /opt/pi-fishing
sudo rm -f /usr/share/applications/pi-fishing.desktop
```
