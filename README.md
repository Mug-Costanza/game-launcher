<div align="center">

<img src="icons/game-launcher.svg" width="96" alt="">

# All Games

One window with every game on a Linux PC: Steam, Epic Games, GOG, EA and other stores, Minecraft, Roblox and emulator games.

[Views](#eleven-views) · [Find a game](#find-a-game) · [Themes](#themes) · [About each game](#about-each-game) · [Games](#games) · [Saves](#saves-on-all-your-computers) · [Keys and controller](#keys-and-controller) · [Install](#install) · [If it doesn't work](#if-it-doesnt-work)

<img src="docs/flow.webp" width="900" alt="All Games in the view Cover Flow: a row of covers, the chosen one in front, with its system and play time below">

</div>

Made with Python and GTK 3 for Linux Mint (Cinnamon, X11). The games, achievements and trailer in these pictures are made up.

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
<td><img src="docs/channels.webp" alt="Pages of covers"></td>
<td><img src="docs/stack.webp" alt="A pile of covers"></td>
</tr>
<tr><th>Infinite Wall</th><th>Infinite Wall, tilted</th><th>Stadium</th></tr>
<tr>
<td><img src="docs/infinite.webp" alt="Five rows of covers that go on past the edges of the window"></td>
<td><img src="docs/tilted.webp" alt="The same wall seen from the side, with seven rows"></td>
<td><img src="docs/stadium.webp" alt="Three rows of covers, each higher and further back"></td>
</tr>
</table>

**List** looks like Steam's library: the games on the left, and on the right the chosen one with its picture, what kind of game it is, play time, saves and achievements. Right goes over to its buttons, and left comes back.

<p align="center"><img src="docs/list.webp" width="800" alt="The view List: Lantern Bay is chosen, with a wide picture, its cover, buttons, the year, genres and a short description, and below when it was last played and 7 of 14 achievements"></p>

**The Infinite Wall** has no end up or down either, and `z` or the right stick tilts it. With fewer than 42 games it shows each one once instead.

**Hold a direction**, on the keyboard or a controller, and it gets faster the longer you hold it.

## Find a game

Every console and store with games has a tab at the top, next to Recent, Favorites and your collections. Consoles and Steam show their logos there, and also in List and Grid. `/` searches in the open tab.

- **Filters**: the funnel beside the search box, or `F`, leaves only one genre, one decade, or what you have or haven't played. The cross beside it, or Esc, takes the filter off.
- **Your own collections**: `C`, or Collections in a game's own menu, puts a game in or takes it out. Each collection with games in it gets a tab; a right-click on that tab renames or deletes it.
- **Sorting**: by name, system, last played or play time, in every view. Grid also has five cover sizes.

<p align="center"><img src="docs/filter.webp" width="600" alt="The panel Filter with buttons for each genre and decade, each with its number of games; Adventure is chosen"></p>

## Themes

There are twenty-six, dark and light. One has Steam's colors, and another, From Cover, takes its colors from the chosen game. `t` puts on the next, `T` the one before.

<table>
<tr>
<td width="50%"><img src="docs/theme-light.webp" alt="The theme Light in Grid"></td>
<td width="50%"><img src="docs/theme-deep.webp" alt="The theme Deep Blue in Cover Flow"></td>
</tr>
<tr>
<td><img src="docs/theme-amber.webp" alt="The theme Amber in List, with typewriter letters"></td>
<td><img src="docs/theme-cover.webp" alt="The theme From Cover in Carousel"></td>
</tr>
<tr>
<td><img src="docs/theme-steam.webp" alt="The theme Steam in List, with a green button Play"></td>
<td><img src="docs/console-gamecube.webp" alt="Console colors: the GameCube tab in indigo"></td>
</tr>
</table>

**Console colors**: a switch above the themes in the view menu. The tab of each console then wears that console's own colors, such as indigo for the GameCube (the last picture above) or green for the Game Boy, and the Steam tab wears Steam's. All other tabs keep your theme. It covers 53 systems and is off at first.

<p align="center"><img src="docs/menu.webp" width="560" alt="The view menu: eleven views, the switch Console colors, themes, accent colors, cover sizes, sorting, updates, Save syncing, Details online, clock, ROMs folder and Shortcuts"></p>

**Accent color**: eight colors, the theme's own, or any other with Custom, below the themes in the view menu. It colors the open tab, Play, what is switched on and the edge of the chosen game, and stays when you change the theme.

**Your own themes**: Customize, at the bottom of the view menu, has nine colors, a typewriter font and scan lines. Changes show at once, and it can fix colors that are hard to read.

<p align="center"><img src="docs/customize.webp" width="700" alt="The window Customize theme, with a color for each part, next to All Games in those colors"></p>

**Clock**: 12-hour or 24-hour, or like the system, in the view menu.

### Screensaver

After five minutes without any input, your games drift by on black, inside the window: as a wall seen from the side, from which one comes forward now and then, or as wide pictures. Any key, click or button brings everything back as it was; Enter or A also chooses the game in front.

<p align="center"><img src="docs/screensaver.webp" width="700" alt="The screensaver: a dim wall of covers seen from the side, with one cover and its name in front"></p>

**Screensaver…** in the view menu sets 2, 5 or 10 minutes or Off, and has **Start now**. Hidden games never show, and your computer's own screen lock is left alone.

## About each game

List shows when a game came out, its genres, who made it and a short description. `I`, or About this game in its own menu, shows the whole text in any view.

Steam's and Heroic's own files on this computer go first. What is missing is asked once per game from Steam's store, [Wikidata](https://www.wikidata.org) or [Wikipedia](https://en.wikipedia.org); only the game's title or Steam number is sent. If it isn't certain which game is meant, the launcher shows nothing instead of a guess. **Details online** in the view menu turns the asking off.

### Trailers

Steam games that have a trailer get a **Trailer** button, in List if there is room and always in About this game. It plays inside the window, and only when you press the button.

<p align="center"><img src="docs/trailer.webp" width="700" alt="The trailer player: a painted sunset, a seek bar at 0:34 of 1:24, and buttons for sound, from the start, ten seconds back, play, ten seconds on, full screen and close"></p>

| | Keys | Xbox controller |
|---|---|---|
| Play or pause | `Space` | Start |
| 10 seconds back, on | `,` `.` | LB, RB |
| Softer, louder | `-` `+` | LT, RT |
| Sound off or on | `m` | X |
| Full screen | `f` | Y |
| From the start | `0` | The button on the screen |
| Close | `Esc` | B |

The mouse can drag the seek bar and the volume, click the picture to pause, and double-click it for the full screen. Trailers need GStreamer with its GTK 3, HLS and H.264 parts; without them there is no button.

### Achievements

List shows how many you have, such as "7 of 14". Choose that, or press `A`, for all of them, the newest first.

<p align="center"><img src="docs/achievements.webp" width="600" alt="The achievements of Lantern Bay: 7 of 14, 50%, with the earned ones and their dates at the top"></p>

- **Steam**: no login. The launcher only reads what Steam keeps on the disk, for the account that was signed in last.
- **RetroAchievements**, for emulator games, is optional and needs your own [RetroAchievements](https://retroachievements.org) account. Choose Achievements in an emulator game's menu and enter your user name and web API key; the key is on their website, in your settings under Keys. It stays in a file that only you can read, is sent only to retroachievements.org, and **Sign out** deletes it.

## Games

- **Other stores**: installed games from [Heroic](https://heroicgameslauncher.com) (Epic Games, GOG, Amazon, itch.io and more) and [Lutris](https://lutris.net) (EA, Ubisoft, Battle.net and more) show up by themselves, each store as its own group. The launcher only reads what those programs keep on the disk; sign in and install games there.
- **Add game**: for anything it doesn't find by itself. Press Add game or `+`, or drop a file on the window: a Linux program, a Windows `.exe` or installer (it runs with Steam's Proton, or Wine), a game file for an emulator, or a program that's already installed. You can change or remove it in the same window.
- **ROMs**: the ROMs button (`f`) opens the ROMs folder, or the chosen console's folder in it, so you can copy games there. **ROMs folder…** in the view menu changes which folder that is, without moving any files. [Where it looks for games](#where-it-looks-for-games) has the folders.
- **Play time**: Steam's, Heroic's or Lutris's own count for their games. For the rest, the launcher counts from when it starts a game until it closes.

### A game's own menu

A right-click, `i`, or Start on a controller opens it: play, favorite, collections, about this game, cover, achievements, launch options and hide.

- **Launch options** work as in Steam: `-windowed`, or `VAR=1 wrapper %command% -windowed`. For emulator games, arguments go to the emulator. Steam starts its own games, so only arguments work for those here. For Heroic's and Lutris's games they are set in Heroic and Lutris.
- **Hidden games** are out of every view, the search and the random pick. While there are any, a Hidden tab at the end shows them, and their menu has **Unhide this game**.
- **Controller**, for games in Dolphin, PCSX2, Cemu and RMG, chooses which of the emulator's own controller profiles this one game uses. It counts also when you start the game in the emulator itself.

<p align="center"><img src="docs/controller.webp" width="600" alt="The panel Controller for a Wii game: the usual controls, Classic pad, Held sideways, With Nunchuk, and the same choice for a GameCube controller"></p>

### While a game starts

A small card shows what is happening: Steam's setup, saves or shaders, with the percentage. It goes away when the game's window is there, or with a click. **Cancel** on it, or B on a controller, stops the start and opens All Games again.

<p align="center"><img src="docs/card.webp" width="700" alt="The card over All Games: Copper Tides, Steam is preparing the graphics (shaders), 42%, and the button Cancel"></p>

All Games closes while you play and comes back, in the same place, as soon as the game has closed.

### Covers

**Game Artwork**, a second program, finds missing covers by itself and lets you swap any picture. **Find artwork** in All Games makes it look at once.

<p align="center"><img src="docs/artwork.webp" width="700" alt="Game Artwork: all games with their covers, a search box and a choice of system"></p>

The **Covers** button opens it, so that you can pick another picture for any game or use your own. `c`, or Choose the cover in a game's own menu, goes straight to that game. Type to search there, or show one console or store, or only what is missing a picture.

## Saves on all your computers

**Save syncing…** in the view menu decides how emulator saves get to your other computers. It shows every save folder it found and how it is doing, and any of them can be left out. List also says it for each emulator game.

| | |
|---|---|
| **Syncthing** | Straight between your own devices. Folders you share already show up by themselves, and **Share folders** adds others |
| **Cloud drive** | Through [rclone](https://rclone.org), signed in with its own `rclone config`. Newer saves are fetched before an emulator game starts, for 12 seconds at most, and changed ones are sent after it |
| **Off** | All Games does nothing with saves |

<p align="center"><img src="docs/saves.webp" width="600" alt="The panel Save syncing: Cloud drive is chosen, and below are the save folders of six systems, each synced"></p>

- **Two computers changed the same save**: the newer one is used, the other is kept, and All Games says so. At the very first sync it asks instead.
- **Earlier saves** keeps the last ten versions of each save, and puts one back if you want.
- **Nothing is deleted** because it is missing somewhere. A save you delete here comes back from the cloud.
- **Save states** are off at first: they are large, and often work only in the emulator version that made them.
- Only saves are copied, never an emulator's keys, logins or system files. Xbox and Switch saves aren't synced.

## Keys and controller

The mouse works too: one click selects, a double-click plays. `?` shows all keys, and **Shortcuts…** in the view menu changes them: choose a key and press another one. If it is taken, the launcher offers to swap.

| Keys | |
|---|---|
| `h` `j` `k` `l`, `w` `a` `s` `d`, arrows | Move |
| `Enter` | Play |
| `/` | Search |
| `F` | Filter by genre, decade or played |
| `m` | Mark a favorite |
| `r` | Pick a random game |
| `v`, `Ctrl+1` to `Ctrl+9`, `g` `i`, `g` `s` | Choose a view |
| `t`, `T` | Next theme, the one before |
| `+` | Add a game |
| `c` | Choose the cover |
| `i` | The game's own menu |
| `I` | About the game |
| `A` | Its achievements |
| `C` | Its collections |
| `S` | Sort by something else |
| `Ctrl` with `+` or `-` | Larger, smaller covers in Grid |
| `z` | Tilt the Infinite Wall |
| `f` | Open the ROMs folder |

| Xbox controller | |
|---|---|
| A | Play |
| B | Go to the top row, with search, the buttons and the views; B again goes back to the games. While a game starts, B cancels it |
| Up from the topmost games | Go to the systems (not in Wheel and Infinite Wall, which go on upward) |
| X | Random game |
| Y | Favorite |
| LB, RB | Previous, next system |
| LT, RT | Previous, next letter |
| Start | The game's own menu |
| Back | Next view |
| Press a stick | Left: views and themes. Right: next theme |
| Right stick sideways | Tilt the Infinite Wall |

The hints on the screen show the buttons of your own controller: Xbox, PlayStation, Nintendo or Steam Deck.

On a **Steam Deck** that Steam connects to this PC, the launcher reads its buttons from the Deck itself, because Steam turns them into keys and clicks outside games; X stays Steam's on-screen keyboard. It can't enter the search box. While a ROM runs that you started here, the Deck is a plain gamepad, so its buttons do what the emulator expects; when the game closes, it goes back to Steam's desktop layout.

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
| Options | `--yes` doesn't ask, `--no-timer` leaves out the regular look for missing covers, `--no-folders` makes no folders for the consoles |
| Update | The Update button (below), or `git pull`, then `./install.sh` again, or open a newer setup file. The version before goes to `~/.local/share/game-launcher/before-update`. Close All Games and open it again |
| Remove | `./uninstall.sh`; with `--all` also your favorites, play times and themes. Games, ROMs and earlier versions of your saves always stay. Without the source: `./AllGames-Setup --unpack allgames`, then `allgames/uninstall.sh` |

### Updates

Once a day, All Games asks GitHub for a newer release. If there is one, an **Update** button appears at the top. It shows what is new, installs it when you say so, and opens All Games again in the same place; if anything goes wrong, the version you had stays. **Look for updates** in the view menu turns this off, and **Check now** asks right away. While this repository is private, it needs the `gh` program, signed in.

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

A theme is one line in `THEMES` in `bin/game-launcher`: a name, nine colors, and what the drawn parts need. A console's colors are a few of those in `CONSOLES`; the rest follows from them.

## Making a release

All Games offers a release to everyone who has an older version.

1. Raise `VERSION` near the top of `bin/game-launcher`, for example to `1.2.0`, and commit that. It is the only place with the number.
2. Run `./make-setup.sh`. It makes `dist/AllGames-Setup` and `dist/AllGames-Setup.sha256`.
3. Make a release with the tag `v` and that number, with both files under exactly those names. The first lines of the notes show in the program:

```sh
gh release create v1.2.0 dist/AllGames-Setup dist/AllGames-Setup.sha256 \
  --title "All Games 1.2.0" --notes "What is new"
```

Drafts, pre-releases and releases without `AllGames-Setup` are passed over, and of the others the highest number counts. If the tag and `VERSION` differ, the update is undone.

## Where the details come from

Wikidata's facts are free for any use (CC0). Descriptions from Wikipedia are under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); the launcher says so below each one and links to the article. Descriptions and trailers from Steam belong to their publishers and are only shown on your computer. None of it is part of this repository.
