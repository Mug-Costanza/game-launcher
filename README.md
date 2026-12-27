# All Games

One window with every game on your PC: Steam, Epic Games, GOG, EA and other stores, Minecraft, Roblox and emulator games. Made with Python and GTK 3 for Linux Mint (Cinnamon, X11), with versions for Windows and Mac.

- **Nine views**: Grid, Cover Flow, Carousel, List, Wall, Wheel, Shelf, Channels, Stack. `v` or Ctrl+1 to 9.
- **Twenty-five themes**, dark and light, and From Cover, which takes its colors from the chosen game. `t` for the next, `T` for the one before.
- **Add game**: for anything it doesn't find by itself. Press Add game or `+`, or drop a file on the window: a Linux program, a Windows `.exe` or installer (it runs with Steam's Proton, or Wine), a game file for an emulator, or a program that's already installed. You can change or remove it in the same window.
- **Other stores**: on Linux, installed games from [Heroic](https://heroicgameslauncher.com) (Epic Games, GOG, Amazon, itch.io and more) and [Lutris](https://lutris.net) (EA, Ubisoft, Battle.net and more) show up by themselves, each store as its own group. The launcher only reads what those programs keep on the disk; sign in and install games there. Windows and Mac are below.
- **Play time**: Steam's, Heroic's or Lutris's own count for their games. For the rest, the launcher counts from when it starts a game until it closes.
- **Save sync**: if Syncthing runs on this computer, each emulator game says whether its saves have reached your other devices. It looks at an emulator's whole save folder, and asks only the Syncthing on this computer.
- **Covers**: the Covers button opens Game Artwork, where you can pick another picture for any game or use your own. `c`, or a right-click on a game, goes straight to that game. Type to search there, or show one console or store, or only what is missing a picture.
- **ROMs**: the ROMs button (`f`) opens the ROMs folder, or the chosen console's folder in it, so you can copy games there.
- **Your own themes**: Customize, at the bottom of the view menu, has nine colors, a typewriter font and scan lines. Changes show at once, and it can fix colors that are hard to read.
- **Vim keys**: `h j k l` (or `w a s d`) move, `/` searches, Enter plays, `m` marks a favorite, `r` picks a random game, `?` shows all keys. Arrow keys, the mouse and an Xbox controller work too. On the controller, LB and RB switch between systems. It can't enter the search box.
- It closes while you play and comes back, in the same place, when the game closes.
- **Game Artwork**, a second program, finds missing covers by itself and lets you swap any picture. **Find artwork** in All Games makes it look at once.

## Install on Linux

```sh
./install.sh
```

It needs `python3-gi`, `python3-gi-cairo` and `gir1.2-gtk-3.0`, and says so if they are missing. `--no-timer` leaves out the regular look for missing covers. Running it again updates the programs; the version before goes to `~/.local/share/game-launcher/before-update`.

## Windows

Windows 10 or later, 64-bit. Run `All-Games-…-windows-setup.exe`, or unpack the zip and open `All Games.exe`. Everything it needs is inside. It isn't signed, so Windows may warn about it.

- Steam and the emulators are found where their installers put them. Emulators that come as a zip can go in `Games\Emulators` in your user folder.
- Add game takes an `.exe`, `.bat` or shortcut, an installer (then it asks for the installed game), or anything in the Start menu.
- Installed games from Epic Games, GOG, the EA app or Origin, Ubisoft Connect, Battle.net, Amazon Games, itch.io and Heroic show up by themselves. GOG and itch.io games start directly, the others through their store's program. **This hasn't been tried with the real store programs yet.**
- ROMs go in `Games\ROMs` in your user folder. The installer makes a folder there for each console; with the zip, the first start does.
- An Xbox controller works.
- Favorites, covers and logs are in `%LOCALAPPDATA%\All Games`. Uninstalling leaves them there.

## Mac

It uses GTK and Python from [Homebrew](https://brew.sh), and shows this command if they are missing:

```sh
brew install gtk+3 pygobject3 adwaita-icon-theme python@3.14
```

Unpack `All-Games-…-macos.tar.gz` and move both apps to Applications. They aren't signed: the first time, choose Open Anyway in System Settings > Privacy & Security. **This version hasn't been tried on a Mac yet.**

- Add game takes an app, a script or a game file, but nothing can be dropped on the window.
- Installed games from Epic Games, GOG, itch.io and Heroic show up by themselves. EA, Ubisoft, Battle.net and Amazon games aren't looked for on a Mac.
- Emulators are found in Applications, ROMs in `Games/ROMs` in your home folder. The first start makes a folder there for each console.
- A controller doesn't work in the launcher, and there are no Xbox 360 games, as Xenia doesn't exist for Mac. Nintendo 64 games use RetroArch.
- After a game you added to Steam by hand, the window waits in the Dock instead of coming back by itself.
- Favorites, covers and logs are in `Library/Application Support/All Games` and `Library/Logs`.

## On both

- Other ROM or emulator folders: one a line in `rom-folders.txt` or `emulator-folders.txt` in the favorites folder, or in the variables `ALL_GAMES_ROMS` and `ALL_GAMES_EMULATORS`.
- Covers are looked for when All Games opens or you press Find artwork; there is no timer.
- The moving views use simpler drawing than on Linux. Setting `ALL_GAMES_GL=1` turns on OpenGL, which may leave black or old parts in the window.

## Where it looks for games on Linux

Steam in `~/.steam/steam`, ROMs in `~/Games/ROMs` and `/mnt/games/ROMs`. Each system has its own folder there, such as `gc`, `wii`, `ps2`, `nes`, `snes`, `gba`, `ps1`, `genesis` or `dreamcast`; all of them are in `SYSTEMS` and `MORE` in the program. A console shows up as soon as its folder has games in it. The installer makes a folder for each console, with a list of which is which, and leaves the ones you have as they are; `game-launcher --folders` does the same.

Games start in Dolphin, Cemu, PCSX2, Azahar, RMG, Xenia, Flycast, melonDS, PPSSPP, RPCS3, xemu or Ryujinx, and everything else in RetroArch, all from Flathub except Xenia. If an emulator or a RetroArch core is missing, the launcher says which one. The drive's place is `DRIVE` near the top of `bin/game-launcher`; change it there if yours is somewhere else.

## Files

| | |
|---|---|
| `bin/game-launcher` | All Games |
| `bin/game-artwork` | Game Artwork |
| `logos/` | Logos for 62 systems, found by the system's name or a short form such as SNES or GBA; where they come from is in `logos/SOURCES.txt` |
| `systemd/` | The timer that looks for missing covers |
| `packaging/` | Builds the Windows and Mac downloads: `packaging/windows/build.py` (needs wine) and `packaging/macos/build.py` |
| `tests/` | `test_platforms.py` pretends to be each system and checks what is found and how it would start |

A theme is one line in `THEMES` in `bin/game-launcher`: a name, nine colors, and what the drawn parts need.
