# All Games

One window with every game on a Linux PC: Steam, Epic Games, GOG, EA and other stores, Minecraft, Roblox and emulator games. Made with Python and GTK 3 for Linux Mint (Cinnamon, X11).

- **Nine views**: Grid, Cover Flow, Carousel, List, Wall, Wheel, Shelf, Channels, Stack. `v` or Ctrl+1 to 9.
- **Twenty-five themes**, dark and light, and From Cover, which takes its colors from the chosen game. `t` for the next, `T` for the one before.
- **Add game**: for anything it doesn't find by itself. Press Add game or `+`, or drop a file on the window: a Linux program, a Windows `.exe` or installer (it runs with Steam's Proton, or Wine), a game file for an emulator, or a program that's already installed. You can change or remove it in the same window.
- **Other stores**: installed games from [Heroic](https://heroicgameslauncher.com) (Epic Games, GOG, Amazon, itch.io and more) and [Lutris](https://lutris.net) (EA, Ubisoft, Battle.net and more) show up by themselves, each store as its own group. The launcher only reads what those programs keep on the disk; sign in and install games there.
- **Recent and Favorites**: their own tabs at the top, in every view.
- **While a game starts**, a small card shows what is happening: Steam's setup, saves or shaders, with the percentage. It goes away when the game's window is there, or with a click.
- **Play time**: Steam's, Heroic's or Lutris's own count for their games. For the rest, the launcher counts from when it starts a game until it closes.
- **Save sync**: if Syncthing runs on this computer, each emulator game says whether its saves have reached your other devices. It looks at an emulator's whole save folder, and asks only the Syncthing on this computer.
- **Covers**: the Covers button opens Game Artwork, where you can pick another picture for any game or use your own. `c`, or a right-click on a game, goes straight to that game. Type to search there, or show one console or store, or only what is missing a picture.
- **ROMs**: the ROMs button (`f`) opens the ROMs folder, or the chosen console's folder in it, so you can copy games there.
- **Your own themes**: Customize, at the bottom of the view menu, has nine colors, a typewriter font and scan lines. Changes show at once, and it can fix colors that are hard to read.
- **Vim keys**: `h j k l` (or `w a s d`) move, `/` searches, Enter plays, `m` marks a favorite, `r` picks a random game, `?` shows all keys. Arrow keys, the mouse (one click selects, a double-click plays) and an Xbox controller work too. On the controller, LB and RB switch between systems. LT and RT jump by letter. On a Steam Deck that Steam connects to this PC, the launcher reads L1, R1, L2 and R2 from the Deck itself, because Steam turns them into keys and clicks outside games. It can't enter the search box.
- It closes while you play and comes back, in the same place, when the game closes.
- **Game Artwork**, a second program, finds missing covers by itself and lets you swap any picture. **Find artwork** in All Games makes it look at once.

## Install

```sh
./install.sh
```

It needs `python3-gi`, `python3-gi-cairo` and `gir1.2-gtk-3.0`, and says so if they are missing. `--no-timer` leaves out the regular look for missing covers. Running it again updates the programs; the version before goes to `~/.local/share/game-launcher/before-update`.

## Where it looks for games

Steam in `~/.steam/steam`, ROMs in `~/Games/ROMs` and `/mnt/games/ROMs`. Each system has its own folder there, such as `gc`, `wii`, `ps2`, `nes`, `snes`, `gba`, `ps1`, `genesis` or `dreamcast`; all of them are in `SYSTEMS` and `MORE` in the program. A console shows up as soon as its folder has games in it. The installer makes a folder for each console, with a list of which is which, and leaves the ones you have as they are; `game-launcher --folders` does the same.

Games start in Dolphin, Cemu, PCSX2, Azahar, RMG, Xenia, Flycast, melonDS, PPSSPP, RPCS3, xemu or Ryujinx, and everything else in RetroArch, all from Flathub except Xenia. If an emulator or a RetroArch core is missing, the launcher says which one. The drive's place is `DRIVE` near the top of `bin/game-launcher`; change it there if yours is somewhere else.

## Files

| | |
|---|---|
| `bin/game-launcher` | All Games |
| `bin/game-artwork` | Game Artwork |
| `logos/` | Logos for 62 systems, found by the system's name or a short form such as SNES or GBA; where they come from is in `logos/SOURCES.txt` |
| `systemd/` | The timer that looks for missing covers |

A theme is one line in `THEMES` in `bin/game-launcher`: a name, nine colors, and what the drawn parts need.
