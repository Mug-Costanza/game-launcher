# All Games

One window with every game on your PC: Steam, Epic Games, GOG, EA and other stores, Minecraft, Roblox and emulator games. Made with Python and GTK 3 for Linux Mint (Cinnamon, X11), with versions for Windows and Mac.

- **Eleven views**: Grid, Cover Flow, Carousel, List, Wall, Wheel, Shelf, Channels, Stack, Infinite Wall, Stadium. `v`, Ctrl+1 to 9, or `gi` and `gs` for the last two. Cover Flow, Carousel, Wheel, Wall, Infinite Wall and Stadium go around: after the last game comes the first again. Infinite Wall has no end up and down either; with fewer than 42 games it shows each once instead. `z`, the Tilt button, or the right stick pushed sideways shows the Infinite Wall from the side; that is remembered.
- **List** looks like Steam's library: the games on the left, and on the right the chosen one with its picture, system, play time and saves. Right goes over to its buttons, and left comes back. Every row has its system's logo, and in Grid the logo is the heading.
- **About each game**: List shows the year it first came out, its genres, how many can play, who made it and a short description. `I`, or About this game in a game's own menu, shows the whole text in any view. Steam's and Heroic's own files on this computer go first; what is missing is asked from Steam's store, [Wikidata](https://www.wikidata.org) and [Wikipedia](https://en.wikipedia.org), once for each game, in the background. Only the game's title or Steam number is sent. A game that can't be told apart for certain gets no description rather than a wrong one. **Details online** in the view menu turns the asking off.
- **Trailers**: Steam games that have one get a Trailer button, in List if there is room and in About this game. It plays inside the window, only when you press it, and needs GStreamer with its GTK 3, HLS and H.264 parts; without them there is no button.
- **Filters**: the funnel beside the search box, or `F`: by genre, by decade, and played or not played, together with the open tab and the search. While one is on, the funnel says which, and the cross beside it or Esc takes it off.
- **Your own collections**: Collections in a game's own menu, or `C`. Make as many as you like, and put a game in or take it out with one press. Each one with games in it is a tab next to Favorites; a right-click on the tab renames or deletes it.
- **Twenty-six themes**, dark and light, one of them Steam's colors, and From Cover, which takes its colors from the chosen game. `t` for the next, `T` for the one before.
- **Accent color**: below the themes in the view menu: eight colors, the theme's own, or any other with Custom. It colors the open tab, Play, what is switched on and the edge of the chosen game, stays when you change the theme, and is made lighter or darker where it would be hard to read.
- **Console colors**: a switch above the themes in the view menu, off at first. The tab of a console wears that console's own color scheme (GameCube indigo, the Wii's white and light blue, Game Boy green, for all 53 systems), and the Steam tab wears Steam's. All, Recent, Favorites and every other tab keep the theme and accent from the view menu, which you can change at any time, also while a console is open. Shortcuts can give the switch a key.
- **Cover size**: five sizes for Grid, in the view menu, or with Ctrl + and Ctrl -, Ctrl 0 for the usual one, or Ctrl and the mouse wheel.
- **Sorting**: by name, system, last played or play time, in every view: in the view menu, at the top of List, or `S` for the next. Letter jumps then go to the next system or stretch of time.
- **Clock**: 12-hour or 24-hour like the system, or always one of them, in the view menu.
- **Screensaver**: after 5 minutes without any input, your games drift by on black, inside the window: a wall seen from the side, from which one comes forward now and then, or wide pictures. Any key, click, mouse movement or controller button only brings everything back as it was; Enter or A chooses the game in front. **Screensaver…** in the view menu sets 2, 5 or 10 minutes or Off, and has **Start now**; Shortcuts can give that a key. It runs only while the window is in front, shows only the open tab's games and never hidden ones, and leaves the system's own screen lock and power saving alone.
- **A game's own menu**: a right-click, `i`, the More button in List, or the controller's menu button (Start). It has Play, favorite, collections, about this game, cover, launch options and Hide.
- **Hidden games** are out of every view, the search and the random pick. While there are any, a Hidden tab at the end shows them; their menu has **Unhide this game**.
- **Launch options** for each game, as in Steam: `-windowed`, or `VAR=1 wrapper %command% -windowed`. For emulator games, arguments go to the emulator. Steam starts its own games, so only arguments work for those here; Open in Steam leads to the rest. For Heroic's and Lutris's games they are set in Heroic and Lutris. The launcher never changes those programs' files.
- **Controller** in an emulator game's own menu: choose which of the emulator's controller profiles this game uses, such as a Wii Remote held sideways, or the usual ones. It works for Dolphin, PCSX2, Cemu and RMG, is kept in the emulator's own settings for that game, and so also counts when you start the game there. The settings file from before is kept beside it.
- **Your own shortcuts**: Shortcuts in the view menu, or Enter in the help (`?`), lists every action with its keys. Choose a key and press another one, add a second one, or remove it. Two keys after each other work with `g` first, as in `gt`. If a key is taken, it says by what and offers to swap. One action or all of them can be reset. Arrows, Page Up and Down, Home, End, Enter and Esc always work, and so does typing in the search box. The help and the tooltips show your keys. A controller can open the list, remove and reset; a new key needs a keyboard.
- **Controller buttons on the screen**: after a controller was used, the bottom line, List's buttons, the starting card and the help show its own buttons (Xbox, PlayStation, Nintendo, Steam Deck, or plain letters for others). With the keyboard or mouse the usual hint is back.
- **Add game**: for anything it doesn't find by itself. Press Add game or `+`, or drop a file on the window: a Linux program, a Windows `.exe` or installer (it runs with Steam's Proton, or Wine), a game file for an emulator, or a program that's already installed. You can change or remove it in the same window.
- **Other stores**: on Linux, installed games from [Heroic](https://heroicgameslauncher.com) (Epic Games, GOG, Amazon, itch.io and more) and [Lutris](https://lutris.net) (EA, Ubisoft, Battle.net and more) show up by themselves, each store as its own group. The launcher only reads what those programs keep on the disk; sign in and install games there. Windows and Mac are below.
- **Recent and Favorites**: their own tabs at the top, in every view.
- **While a game starts**, a small card shows what is happening: Steam's setup, saves or shaders, with the percentage. It goes away when the game's window is there, or with a click. **Cancel** on it, or B on a controller, stops the start and opens All Games again.
- **Play time**: Steam's, Heroic's or Lutris's own count for their games. For the rest, the launcher counts from when it starts a game until it closes.
- **Achievements**: List shows how many you have, such as "12 of 40". Choose that, press `A`, or open a game's own menu for the whole list, with the newest first. Steam games need no login: the launcher only reads what Steam keeps on the disk, for the account that was signed in last. The pictures come from Steam's public address and are kept.
- **RetroAchievements** for emulator games is optional and needs your own [RetroAchievements](https://retroachievements.org) account. Choose Achievements in an emulator game's menu, or RetroAchievements account under **ROMs folder…** in the view menu, and enter your user name and web API key; the key is on their website, in your settings under Keys. It is kept in a file of its own that only you can read, goes only to retroachievements.org, and Sign out deletes it. Games are recognized by their file where that is possible, and otherwise by their exact title; the list then says so. It asks at most every four hours, or after you played.
- **Save sync**: if Syncthing runs on this computer, each emulator game says whether its saves have reached your other devices. It looks at an emulator's whole save folder, and asks only the Syncthing on this computer.
- **Save syncing**: in the view menu, you decide how emulator saves get to your other computers: **Syncthing** straight between them, a **cloud drive**, or **Off**. The panel shows which save folders were found and how each is doing, and a folder can be left out. Save states are off at first: they are large and often work only in the version of the emulator that made them. Only saves are copied, never an emulator's keys, logins or system files.
  - With Syncthing, folders that you share already show up by themselves. **Share folders** adds others, with the device you choose and older versions kept for 90 days; press it on the other device too. Folders that Syncthing has already are never changed.
  - The cloud drive needs [rclone](https://rclone.org), signed in with its own `rclone config`; All Games sees only the names of your drives. Newer saves are fetched before an emulator game starts, for 12 seconds at most, and changed ones are sent when it has closed. Without a connection you play with the saves you have. A folder that Syncthing shares is left to Syncthing.
  - If a save changed on two computers, the newer one is used and the other is kept, and All Games says so. At the very first sync it asks instead. Nothing is deleted because it is missing somewhere: a save that you delete here comes back from the cloud. **Earlier saves** has the last ten versions of each save, three of a save state, and puts one back; the cloud keeps as many in `Older versions`.
  - Xbox and Switch saves aren't synced: xemu keeps them inside a whole hard disk, and Ryujinx numbers them differently on each computer.
- **Covers**: the Covers button opens Game Artwork, where you can pick another picture for any game or use your own. `c`, or Choose the cover in a game's own menu, goes straight to that game. Type to search there, or show one console or store, or only what is missing a picture.
- **ROMs**: the ROMs button (`f`) opens the ROMs folder, or the chosen console's folder in it, so you can copy games there. **ROMs folder…** in the view menu changes which folder that is, without moving any files; a console's folder in it can have any of its names, such as `n64`, `N64` or `Nintendo 64`.
- **Your own themes**: Customize, at the bottom of the view menu, has nine colors, a typewriter font and scan lines. Changes show at once, and it can fix colors that are hard to read.
- **Hold a direction**, on the keyboard or a controller, and it gets faster the longer it is held.
- **Vim keys**: `h j k l` (or `w a s d`) move, `/` searches, Enter plays, `m` marks a favorite, `r` picks a random game, `?` shows all keys. These are the usual ones, and each can be changed. Arrow keys, the mouse (one click selects, a double-click plays) and an Xbox controller work too. On the controller, LB and RB switch between systems. B goes to the row at the top, with search, the buttons and the views, and B again goes back to the games. Up from the topmost games goes to the systems first (not in Wheel and Infinite Wall, which go on upward). LT and RT jump by letter. Start opens the game's menu, Back goes to the next view, and pressing the left stick opens the view menu. On a Steam Deck that Steam connects to this PC, the launcher reads its buttons from the Deck itself, because Steam turns them into keys and clicks outside games; X stays Steam's on-screen keyboard. It can't enter the search box.
- It closes while you play and comes back, in the same place, when the game closes.
- **Updates**: once a day it asks GitHub for a newer release. If there is one, an Update button appears at the top; it shows what is new, installs it, and opens All Games again in the same place. Nothing is installed without that. **Look for updates** in the view menu turns it off, and **Check now** asks right away. While this repository is private, it needs the `gh` program, signed in.
- **Game Artwork**, a second program, finds missing covers by itself and lets you swap any picture. **Find artwork** in All Games makes it look at once.

## Install on Linux

For Linux Mint, or another Debian or Ubuntu system, with Cinnamon or a similar desktop on X11.

**With the setup file**

1. Get `AllGames-Setup`. While this repository is private and has no downloads, make it yourself with `./make-setup.sh`; it lands in `dist/` and can be copied to another PC.
2. Right-click it, Properties, Permissions, and allow it to run as a program. A download loses that permission; a copy on a USB stick may too.
3. Double-click it and choose Run. If something is missing, it asks before installing that, and your password is needed only then.

**From the source**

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
| Update | The Update button at the top, or `git pull`, then `./install.sh` again, or open a newer setup file. The version before goes to `~/.local/share/game-launcher/before-update`. Close All Games and open it again |
| Remove | `./uninstall.sh`; with `--all` also your favorites, play times and themes. Games, ROMs and earlier versions of your saves always stay. Without the source: `./AllGames-Setup --unpack allgames`, then `allgames/uninstall.sh` |

**If it doesn't work**

- Nothing happens on a double-click: run `./AllGames-Setup` in a terminal to see why.
- A game doesn't start: the reason is in `~/.cache/game-launcher.log`.
- An emulator is missing: choose one of its games, and the launcher says what to install.

## Windows

Windows 10 or later, 64-bit. Run `All-Games-windows-setup.exe`, or unpack the zip and open `All Games.exe`. Everything it needs is inside. It isn't signed, so Windows may warn about it.

- Steam and the emulators are found where their installers put them. Emulators that come as a zip can go in `Games\Emulators` in your user folder.
- Add game takes an `.exe`, `.bat` or shortcut, an installer (then it asks for the installed game), or anything in the Start menu.
- Installed games from Epic Games, GOG, the EA app or Origin, Ubisoft Connect, Battle.net, Amazon Games, itch.io and Heroic show up by themselves. GOG and itch.io games start directly, the others through their store's program. **This hasn't been tried with the real store programs yet.**
- ROMs go in `Games\ROMs` in your user folder. The installer makes a folder there for each console; with the zip, the first start does.
- An Xbox controller works, or any other that Windows sees as one.
- Trailers play with parts of GStreamer that come along.
- Launch options take only arguments, no variables or `%command%`. Games from a store's program have theirs in that program.
- Not on Windows: the update button (get the newer setup file; your settings stay), the Steam Deck as a controller, and the screensaver's moving scene.
- Save syncing looks for `rclone` or Syncthing on the PC, as on Linux.
- Favorites, covers and logs are in `%LOCALAPPDATA%\All Games`: `messages.log` is the launcher's, `games.log` the games'. Uninstalling leaves them there.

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
| `install.sh`, `uninstall.sh` | Put it in place and take it away |
| `make-setup.sh` | Makes the one-file setup |
| `packaging/` | Builds the Windows and Mac downloads: `packaging/windows/build.py` (needs wine) and `packaging/macos/build.py` |
| `tests/` | `test_platforms.py` pretends to be each system and checks what is found and how it would start |

A theme is one line in `THEMES` in `bin/game-launcher`: a name, nine colors, and what the drawn parts need. A console's colors are a few of those in `CONSOLES`; the rest follows from them.

## Where the details come from

Wikidata's facts are free for any use (CC0). Descriptions from Wikipedia are under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); the launcher says so below each one and links to the article. Descriptions and trailers from Steam belong to their publishers, are only shown on your computer, and come from an address that Steam's own store uses, which could change. The answers are kept in `~/.local/share/game-launcher/details.json`, and none of them are part of this repository.

## Making a release

All Games offers a release to everyone who has an older version, so:

1. Raise `VERSION` near the top of `bin/game-launcher`, for example to `1.2.0`, and commit that. It is the only place with the number.
2. Run `./make-setup.sh`. It makes `dist/AllGames-Setup` and `dist/AllGames-Setup.sha256`.
3. Make a release with the tag `v` and that number, with both files under exactly those names: `gh release create v1.2.0 dist/AllGames-Setup dist/AllGames-Setup.sha256 --title "All Games 1.2.0" --notes "What is new"`. The first eight lines of the notes show in the program.

Drafts, pre-releases, and releases without `AllGames-Setup`, such as those for Windows and macOS, are passed over; of the others the highest number counts. A tag can only have one release, so a number that a Windows and macOS release has already can't be used again. If the tag and `VERSION` differ, the update is undone.
