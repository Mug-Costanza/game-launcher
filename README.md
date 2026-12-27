<div align="center">

<img src="icons/game-launcher.svg" width="96" alt="">

# All Games

One window with every game on a Linux PC: Steam, Epic Games, GOG, EA and other stores, Minecraft, Roblox and emulator games.

[Views](#eleven-views) · [Themes](#themes) · [Games](#games) · [Keys and controller](#keys-and-controller) · [Install](#install) · [If it doesn't work](#if-it-doesnt-work)

<img src="docs/flow.webp" width="900" alt="All Games in the view Cover Flow: a row of covers, the chosen one in front, with its system and play time below">

</div>

Made with Python and GTK 3 for Linux Mint (Cinnamon, X11). The games in these pictures are made up.

## Eleven views

Press `v` to choose one, `Ctrl+1` to `Ctrl+9`, or `g` `i` and `g` `s` for the last two. Cover Flow, Carousel, Wall, Wheel, Infinite Wall and Stadium go around: after the last game comes the first again.

<table>
<tr><th width="33%">1 Grid</th><th width="33%">2 Cover Flow</th><th width="33%">3 Carousel</th></tr>
<tr>
<td><img src="docs/grid.webp" alt="Rows of covers: recently played, favorites, all games"></td>
<td><img src="docs/flow.webp" alt="Covers at an angle, the chosen one in front"></td>
<td><img src="docs/carousel.webp" alt="One large cover with smaller ones beside it"></td>
</tr>
<tr><th>4 List</th><th>5 Wall</th><th>6 Wheel</th></tr>
<tr>
<td><img src="docs/list.webp" alt="Names on the left, the chosen game on the right"></td>
<td><img src="docs/wall.webp" alt="Three curved rows of covers"></td>
<td><img src="docs/wheel.webp" alt="A large cover, and a wheel of small ones on the right"></td>
</tr>
<tr><th>7 Shelf</th><th>8 Channels</th><th>9 Stack</th></tr>
<tr>
<td><img src="docs/shelf.webp" alt="Game cases on shelves, seen from the side"></td>
<td><img src="docs/channels.webp" alt="Pages of wide tiles"></td>
<td><img src="docs/stack.webp" alt="A pile of covers"></td>
</tr>
<tr><th>Infinite Wall</th><th>Infinite Wall, tilted</th><th>Stadium</th></tr>
<tr>
<td><img src="docs/infinite.webp" alt="Five rows of covers that go on past the edges of the window"></td>
<td><img src="docs/tilted.webp" alt="The same wall seen from the side, with seven rows"></td>
<td><img src="docs/stadium.webp" alt="Three rows of covers, each higher and further back"></td>
</tr>
</table>

**List** looks like Steam's library: the games on the left, and on the right the chosen one with its picture, play time and saves.

<p align="center"><img src="docs/list.webp" width="800" alt="The view List: Lantern Bay is chosen, with a wide picture, its cover, the buttons Play, Favorite and Cover, and when it was last played"></p>

**Recent and Favorites** have their own tabs at the top, in every view. Games can be sorted by name, system, last played or play time, and Grid has five cover sizes.

## Themes

There are twenty-five, dark and light, and one of them, From Cover, takes its colors from the chosen game. `t` puts on the next, `T` the one before.

<table>
<tr>
<td width="50%"><img src="docs/theme-light.webp" alt="The theme Light in Grid"></td>
<td width="50%"><img src="docs/theme-deep.webp" alt="The theme Deep Blue in Cover Flow"></td>
</tr>
<tr>
<td><img src="docs/theme-amber.webp" alt="The theme Amber in List, with typewriter letters"></td>
<td><img src="docs/theme-cover.webp" alt="The theme From Cover in Carousel"></td>
</tr>
</table>

**Accent color**: eight colors, the theme's own, or any other, below the themes in the view menu. It stays when you change the theme.

**Your own themes**: Customize, at the bottom of the view menu, has nine colors, a typewriter font and scan lines. Changes show at once, and it can fix colors that are hard to read.

<p align="center"><img src="docs/customize.webp" width="700" alt="The window Customize theme, with a color for each part, next to All Games in those colors"></p>

## Games

- **Other stores**: installed games from [Heroic](https://heroicgameslauncher.com) (Epic Games, GOG, Amazon, itch.io and more) and [Lutris](https://lutris.net) (EA, Ubisoft, Battle.net and more) show up by themselves, each store as its own group. The launcher only reads what those programs keep on the disk; sign in and install games there.
- **Add game**: for anything it doesn't find by itself. Press Add game or `+`, or drop a file on the window: a Linux program, a Windows `.exe` or installer (it runs with Steam's Proton, or Wine), a game file for an emulator, or a program that's already installed. You can change or remove it in the same window.
- **ROMs**: the ROMs button (`f`) opens the ROMs folder, or the chosen console's folder in it, so you can copy games there. **ROMs folder…** in the view menu changes which folder that is, without moving any files. [Where it looks for games](#where-it-looks-for-games) has the folders.
- **Play time**: Steam's, Heroic's or Lutris's own count for their games. For the rest, the launcher counts from when it starts a game until it closes.
- **Save sync**: if Syncthing runs on this computer, each emulator game says whether its saves have reached your other devices. It looks at an emulator's whole save folder, and asks only the Syncthing on this computer.

### A game's own menu

A right-click, `i`, or Start on a controller opens it: play, favorite, cover, launch options and hide.

- **Launch options** work as in Steam: `-windowed`, or `VAR=1 wrapper %command% -windowed`. For emulator games, arguments go to the emulator. Steam starts its own games, so only arguments work for those here. For Heroic's and Lutris's games they are set in Heroic and Lutris.
- **Hidden games** are out of every view, the search and the random pick. While there are any, a Hidden tab at the end shows them, and their menu has **Unhide this game**.

### While a game starts

A small card shows what is happening: Steam's setup, saves or shaders, with the percentage. It goes away when the game's window is there, or with a click. **Cancel** on it, or B on a controller, stops the start and opens All Games again.

<p align="center"><img src="docs/card.webp" width="700" alt="The card over All Games: Copper Tides, Steam is preparing the graphics (shaders), 42%, and the button Cancel"></p>

All Games closes while you play and comes back, in the same place, when the game closes.

### Covers

**Game Artwork**, a second program, finds missing covers by itself and lets you swap any picture. **Find artwork** in All Games makes it look at once.

<p align="center"><img src="docs/artwork.webp" width="700" alt="Game Artwork: all games with their covers, a search box and a choice of system"></p>

The **Covers** button opens it, so that you can pick another picture for any game or use your own. `c`, or Choose the cover in a game's own menu, goes straight to that game. Type to search there, or show one console or store, or only what is missing a picture.

## Keys and controller

The mouse works too: one click selects, a double-click plays. `?` shows all keys, and **Shortcuts…** in the view menu changes them: choose a key and press another one. If it is taken, the launcher offers to swap.

| Keys | |
|---|---|
| `h` `j` `k` `l`, `w` `a` `s` `d`, arrows | Move |
| `Enter` | Play |
| `/` | Search |
| `m` | Mark a favorite |
| `r` | Pick a random game |
| `v`, `Ctrl+1` to `Ctrl+9`, `g` `i`, `g` `s` | Choose a view |
| `t`, `T` | Next theme, the one before |
| `+` | Add a game |
| `c` | Choose the cover |
| `i` | The game's own menu |
| `S` | Sort by something else |
| `Ctrl` with `+` or `-` | Larger, smaller covers in Grid |
| `z` | Tilt the Infinite Wall |
| `f` | Open the ROMs folder |

| Xbox controller | |
|---|---|
| A | Play |
| B, or up from the topmost games | Go to the buttons and systems at the top (in Wheel only B). While a game starts, B cancels it |
| X | Random game |
| Y | Favorite |
| LB, RB | Previous, next system |
| LT, RT | Previous, next letter |
| Start | The game's own menu |
| Back | Next view |
| Press a stick | Left: views and themes. Right: next theme |
| Right stick sideways | Tilt the Infinite Wall |

The hints on the screen show the buttons of your own controller: Xbox, PlayStation, Nintendo or Steam Deck.

On a **Steam Deck** that Steam connects to this PC, the launcher reads its buttons from the Deck itself, because Steam turns them into keys and clicks outside games; X stays Steam's on-screen keyboard. It can't enter the search box.

## Install

For Linux Mint, or another Debian or Ubuntu system, with Cinnamon or a similar desktop on X11.

### With the setup file

1. Get `AllGames-Setup`. While this repository is private and has no downloads, make it yourself with `./make-setup.sh`; it lands in `dist/` and can be copied to another PC.
2. Right-click it, Properties, Permissions, and allow it to run as a program. A download loses that permission; a copy on a USB stick may too.
3. Double-click it and choose Run. If something is missing, it asks before installing that, and your password is needed only then.

### From the source

```sh
gh repo clone Mug-Costanza/game-launcher
cd game-launcher
./install.sh
```

Then open **All Games** from the menu. Both ways put everything in your own home folder and make a folder for each console in your ROMs folder.

| | |
|---|---|
| Needs | `python3-gi`, `python3-gi-cairo`, `gir1.2-gtk-3.0`; the installer offers to install them |
| Options | `--yes` doesn't ask, `--no-timer` leaves out the regular look for missing covers |
| Update | `git pull`, then `./install.sh` again, or open a newer setup file. The version before goes to `~/.local/share/game-launcher/before-update`. Close All Games and open it again |
| Remove | `./uninstall.sh`; with `--all` also your favorites, play times and themes. Games and ROMs always stay. Without the source: `./AllGames-Setup --unpack allgames`, then `allgames/uninstall.sh` |

For Windows and macOS there is a separate version on the `mac-windows` branch.

## If it doesn't work

- Nothing happens on a double-click: run `./AllGames-Setup` in a terminal to see why.
- A game doesn't start: the reason is in `~/.cache/game-launcher.log`.
- An emulator is missing: choose one of its games, and the launcher says what to install.

## Where it looks for games

Steam in `~/.steam/steam`, ROMs in the folder you choose with **ROMs folder…** in the view menu; without that, `~/Games/ROMs` and `/mnt/games/ROMs`. Each system has its own folder there, such as `gc`, `wii`, `ps2`, `nes`, `snes`, `gba`, `ps1`, `genesis` or `dreamcast`; all of them are in `SYSTEMS` and `MORE` in the program. A console shows up as soon as its folder has games in it. The installer makes a folder for each console, with a list of which is which, and leaves the ones you have as they are; `game-launcher --folders` does the same.

Games start in Dolphin, Cemu, PCSX2, Azahar, RMG, Xenia, Flycast, melonDS, PPSSPP, RPCS3, xemu or Ryujinx, and everything else in RetroArch, all from Flathub except Xenia. If an emulator or a RetroArch core is missing, the launcher says which one. The drive's place is `DRIVE` near the top of `bin/game-launcher`; change it there if yours is somewhere else.

## Files

| | |
|---|---|
| `bin/game-launcher` | All Games |
| `bin/game-artwork` | Game Artwork |
| `logos/` | Logos for 62 systems, found by the system's name or a short form such as SNES or GBA; where they come from is in `logos/SOURCES.txt` |
| `systemd/` | The timer that looks for missing covers |
| `install.sh`, `uninstall.sh` | Put it in place and take it away |
| `make-setup.sh` | Makes the one-file setup |

A theme is one line in `THEMES` in `bin/game-launcher`: a name, nine colors, and what the drawn parts need.
