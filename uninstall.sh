#!/bin/bash
# Takes All Games and Game Artwork away again. Games, ROMs and Steam stay as they are. --all: also forget favorites, play times, themes and the chosen covers.
set -euo pipefail
share=$HOME/.local/share; units=$HOME/.config/systemd/user
if [ -e "$units/game-artwork.timer" ]; then systemctl --user disable --now game-artwork.timer 2>/dev/null || true; fi
rm -f "$units/game-artwork.timer" "$units/game-artwork.service"; systemctl --user daemon-reload 2>/dev/null || true
for f in game-launcher game-artwork; do rm -f "$HOME/.local/bin/$f" "$share/icons/$f.svg" "$share/applications/$f.desktop"; done
rm -rf "$share/game-launcher/logos" "$share/game-launcher/before-update"
rm -rf "$HOME/.cache/game-launcher/code"                                   # the program's own code, kept for a quicker start
if [ "${1:-}" = --all ]; then
  if [ -d "$share/game-launcher/saves/earlier" ]; then                     # copies of your saves are never thrown away
    find "$share/game-launcher" -mindepth 1 -maxdepth 1 ! -name saves -exec rm -rf {} +
    echo "All Games is gone, with its favorites, play times and themes. Earlier versions of your emulator saves are still in ~/.local/share/game-launcher/saves/earlier."
  else rm -rf "$share/game-launcher"; echo "All Games is gone, with its favorites, play times and themes."; fi
else echo "All Games is gone. Your favorites, play times and themes are still in ~/.local/share/game-launcher, in case you install it again."; fi
