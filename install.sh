#!/bin/bash
# Installs All Games and Game Artwork for the present user. Safe to run again: the version before is kept.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); share=${XDG_DATA_HOME:-$HOME/.local/share}
[ "$share" = "$HOME/.local/share" ] || { echo "This program keeps its files in ~/.local/share; XDG_DATA_HOME is set to something else."; exit 1; }
/usr/bin/python3 -c 'import gi, cairo; gi.require_version("Gtk", "3.0"); from gi.repository import Gtk' 2>/dev/null || {
    echo "GTK for Python is missing. Install it with:"; echo "  sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0"; exit 1; }
old=$share/game-launcher/before-update; mkdir -p "$HOME/.local/bin" "$share"/{applications,icons,game-launcher/logos} "$old"
for f in game-launcher game-artwork; do
    [ ! -e "$HOME/.local/bin/$f" ] || cp -p "$HOME/.local/bin/$f" "$old/$f"
    install -m 755 "$here/bin/$f" "$HOME/.local/bin/$f"; install -m 644 "$here/icons/$f.svg" "$share/icons/$f.svg"
done
install -m 644 "$here"/logos/* "$share/game-launcher/logos/"
entry() { printf '[Desktop Entry]\nType=Application\nName=%s\nComment=%s\nExec="%s"\nIcon=%s\nCategories=Game;\nKeywords=%s\n' "$2" "$3" "$HOME/.local/bin/$1" "$share/icons/$1.svg" "$4" > "$share/applications/$1.desktop"; }
entry game-launcher "All Games" "Every game on this PC in one window" "games;launcher;roms;steam;"
entry game-artwork "Game Artwork" "Finds missing covers for All Games and Steam, and lets you change any picture" "covers;artwork;box art;steam;"
if [ "${1:-}" != --no-timer ] && systemctl --user show-environment >/dev/null 2>&1; then
    mkdir -p "$HOME/.config/systemd/user"; install -m 644 "$here"/systemd/* "$HOME/.config/systemd/user/"
    systemctl --user daemon-reload; systemctl --user enable --now game-artwork.timer
fi
"$HOME/.local/bin/game-launcher" --folders || true      # a folder for each console; what is there stays as it is
echo "Installed. Open \"All Games\" from the menu, or run: ~/.local/bin/game-launcher"
