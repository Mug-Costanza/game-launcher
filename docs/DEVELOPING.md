# Developing

For people who want to change All Games or build it themselves. [Back to the front page](../README.md) · [Guide](GUIDE.md)

All Games is made with Python and GTK 3, for Linux Mint (Cinnamon, X11), with a platform layer for Windows and macOS in the same two programs.

## From the source

```sh
gh repo clone Mug-Costanza/game-launcher
cd game-launcher
./install.sh
```

Then open **All Games** from the menu. This puts everything in your own home folder, as `AllGames-Setup` does, and makes a folder for each console in your ROMs folder.

| | |
|---|---|
| Needs | `python3-gi`, `python3-gi-cairo`, `gir1.2-gtk-3.0`; the installer offers to install them |
| Options | `--yes` doesn't ask and doesn't open All Games at the end, `--no-timer` leaves out the regular look for missing covers, `--no-folders` makes no folders for the consoles |
| Update | The Update button (see [Updates](GUIDE.md#updates)), or `git pull`, then `./install.sh` again, or open a newer setup file. The version before goes to `~/.local/share/game-launcher/before-update`. Close All Games and open it again |
| Remove | `./uninstall.sh`; with `--all` also your favorites, play times and themes. Games, ROMs and earlier versions of your saves always stay. Without the source: `./AllGames-Setup --unpack allgames`, then `allgames/uninstall.sh` |

While this repository is private and has no downloads, `./make-setup.sh` makes the setup files yourself; they land in `dist/` and can be copied to another PC. A download or a copy on a USB stick can lose the permission to run as a program: right-click `AllGames-Setup`, Properties, Permissions, and allow it.

## Files

| | |
|---|---|
| `bin/game-launcher` | All Games |
| `bin/game-artwork` | Game Artwork |
| `logos/` | Logos for 62 systems, found by the system's name or a short form such as SNES or GBA; where they come from is in `logos/SOURCES.txt` |
| `systemd/` | The timer that looks for missing covers |
| `install.sh`, `uninstall.sh` | Put it in place and take it away |
| `package/` | The `.deb`'s description, menu entries and copyright note |
| `packaging/windows/`, `packaging/macos/` | The Windows build, which runs on Linux with Wine, and the Mac build, which runs on a Mac; both are `build.py VERSION WORK OUT`. What the Mac app has inside is in `packaging/macos/packages.txt` |
| `tests/test_platforms.py` | Which games are found and how they start on Linux, a Mac and Windows |
| `make-setup.sh` | Makes `All-Games.deb` and the one-file setup |

The first line of `bin/game-launcher` keeps the program's compiled code in `~/.cache/game-launcher/code`, which makes every start after the first a quarter of a second faster; it must stay shorter than 256 characters. The menu sounds and backgrounds are worked out by helper processes, `game-launcher --sound`, the first time a style is used.

A theme is one line in `THEMES` in `bin/game-launcher`: a name, nine colors, and what the drawn parts need. A console's colors are a few of those in `CONSOLES`; the rest follows from them. What else makes it recognizable, such as its Play button, is in `LOOKS`, and the consoles in `WORN` are themes too.

## The download page

`index.html` is the page at https://mug-costanza.github.io/game-launcher/. It is one file without a build step: GitHub Pages shows `main` as it is (**Settings**, **Pages**, **Deploy from a branch**, `main`, `/ (root)`; `.nojekyll` keeps it from being built), so a push changes it. Its pictures are in `docs`. Its buttons always lead to the newest release, and only the macOS file, whose name has the version in it, is chosen on the release's own page. The `.gif` files are for the front page, the `.mp4` and `.webp` files of the same names for this one.

## Making a release

All Games offers a release to everyone who has an older version.

1. Raise `VERSION` near the top of `bin/game-launcher`, for example to `1.2.0`. It is the only place with the number.
2. Write what is new in `.github/release-notes.md`, with the version in its first line (`<!-- 1.2.0 -->`). The first lines below that show in the program. Commit both to `main`.
3. On GitHub, open **Actions**, **Release**, and press **Run workflow**. From a terminal: `gh workflow run release.yml`.

GitHub then builds the downloads for Windows, macOS and Linux, installs and starts each on the system it is for, and publishes the release with all of them at once. If one doesn't work, nothing is published. It takes about a quarter of an hour. Nothing is signed.

The same builds run after every change to the program on `main` (`.github/workflows/builds.yml`), so that a fault shows before the release. Their files are under **Actions**, **Builds**, for two weeks.

A release made by hand works too: the files that are missing in it are added. Until then its download links lead nowhere, since they always go to the newest release. On your own computer, `./make-setup.sh` makes the Linux files in `dist/`, and `packaging/windows/build.py` and `packaging/macos/build.py` the others.

Drafts, pre-releases and releases without the right file (`All-Games.deb` for the package, `AllGames-Setup` for the copy in a home folder) are passed over by the program, and of the others the highest number counts. If the tag and `VERSION` differ, the update is undone.
