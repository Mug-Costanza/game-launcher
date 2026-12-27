#!/bin/bash
# Takes All Games and Game Artwork away again. Games, ROMs and Steam stay as they are. --all: also forget favorites, play times, themes and the chosen covers.
set -euo pipefail
share=$HOME/.local/share; units=$HOME/.config/systemd/user
if [ -e "$units/game-artwork.timer" ]; then systemctl --user disable --now game-artwork.timer 2>/dev/null || true; fi
rm -f "$units/game-artwork.timer" "$units/game-artwork.service"; systemctl --user daemon-reload 2>/dev/null || true
for f in game-launcher game-artwork; do rm -f "$HOME/.local/bin/$f" "$share/icons/$f.svg" "$share/applications/$f.desktop"; done
rm -rf "$share/game-launcher/logos" "$share/game-launcher/before-update"
if [ "${1:-}" = --all ]; then rm -rf "$share/game-launcher"; echo "All Games is gone, with its favorites, play times and themes."
else echo "All Games is gone. Your favorites, play times and themes are still in ~/.local/share/game-launcher, in case you install it again."; fi
