#!/bin/bash
# Installs All Games for the user who runs it. Safe to run again: that updates it. In a terminal it asks there, otherwise in a window.
# --yes: don't ask, also not before installing missing packages. --no-timer: no regular look for missing covers. --no-folders: no folders for the consoles. An update from inside the program uses these.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); name="All Games"; yes=; timer=1; folders=1; share=$HOME/.local/share; version=$(sed -n 's/^VERSION = "\([0-9.]*\)".*/\1/p' "$here/bin/game-launcher")
for a in "$@"; do case $a in --yes) yes=1;; --no-timer) timer=;; --no-folders) folders=;; *) echo "Unknown option: $a"; exit 2;; esac; done
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, without sudo."; exit 1; }
if [ -t 0 ] || [ -n "$yes" ] || [ -z "${DISPLAY:-}" ] || ! command -v zenity >/dev/null; then window=; else window=1; fi
tell() { if [ -n "$window" ]; then zenity --info --no-markup --width=420 --title="$name" --text="$1" 2>/dev/null || true; else echo "$1"; fi; }
fail() { if [ -n "$window" ]; then zenity --error --no-markup --width=420 --title="$name" --text="$1" 2>/dev/null || true; else echo "$1" >&2; fi; exit 1; }
ask() { [ -z "$yes" ] || return 0; if [ -n "$window" ]; then zenity --question --no-markup --width=420 --title="$name" --text="$1" 2>/dev/null; else [ -t 0 ] || return 1; read -rp "$1 [Y/n] " a; [[ ! $a =~ ^[Nn] ]]; fi; }
trap 'fail "$name could not be installed (line $LINENO). Run ./install.sh in a terminal to see why."' ERR

# --- what it needs
if ! command -v dpkg-query >/dev/null; then echo "Not a Debian, Ubuntu or Mint system: please see to it yourself that you have the equivalent of: python3 python3-gi python3-gi-cairo gir1.2-gtk-3.0"
else
    missing=()
    for p in python3 python3-gi python3-gi-cairo gir1.2-gtk-3.0; do dpkg-query -W -f '${Status}' "$p" 2>/dev/null | grep -q 'ok installed' || missing+=("$p"); done
    if [ ${#missing[@]} -gt 0 ]; then
        ask "$name needs these packages from your system's own software source: ${missing[*]}. Install them now? It asks for your password." || fail "Nothing was installed. $name needs: sudo apt install ${missing[*]}"
        if [ -n "$window" ]; then pkexec apt-get install -y "${missing[@]}"; else sudo apt-get install -y "${missing[@]}"; fi || fail "The packages could not be installed. Try: sudo apt update && sudo apt install ${missing[*]}"
    fi
fi
[ "${XDG_DATA_HOME:-$share}" = "$share" ] || fail "This program keeps its files in ~/.local/share, but XDG_DATA_HOME is set to something else."

# --- the program
old=$share/game-launcher/before-update; mkdir -p "$HOME/.local/bin" "$share"/{applications,icons,game-launcher/logos} "$old"
# first everything beside its place, then all at once: if the disk is full, what is there still works
trap 'rm -f "$HOME"/.local/bin/game-{launcher,artwork}.new "$share"/icons/game-{launcher,artwork}.svg.new; fail "$name could not be installed (line $LINENO). Run ./install.sh in a terminal to see why."' ERR
for f in game-launcher game-artwork; do install -m 755 "$here/bin/$f" "$HOME/.local/bin/$f.new"; install -m 644 "$here/icons/$f.svg" "$share/icons/$f.svg.new"; done
install -m 644 "$here"/logos/* "$share/game-launcher/logos/"
for f in game-launcher game-artwork; do [ ! -e "$HOME/.local/bin/$f" ] || cp -p "$HOME/.local/bin/$f" "$old/$f"; done
for f in game-launcher game-artwork; do mv -f "$HOME/.local/bin/$f.new" "$HOME/.local/bin/$f"; mv -f "$share/icons/$f.svg.new" "$share/icons/$f.svg"; done
entry() { printf '[Desktop Entry]\nType=Application\nName=%s\nComment=%s\nExec="%s"\nIcon=%s\nCategories=Game;\nKeywords=%s\n' "$2" "$3" "$HOME/.local/bin/$1" "$share/icons/$1.svg" "$4" > "$share/applications/$1.desktop"; }
entry game-launcher "All Games" "Every game on this PC in one window" "games;launcher;roms;steam;"
entry game-artwork "Game Artwork" "Finds missing covers for All Games and Steam, and lets you change any picture" "covers;artwork;box art;steam;"
if [ -n "$timer" ] && systemctl --user show-environment >/dev/null 2>&1; then
    mkdir -p "$HOME/.config/systemd/user"; install -m 644 "$here"/systemd/* "$HOME/.config/systemd/user/"
    systemctl --user daemon-reload; systemctl --user enable --now game-artwork.timer
fi
[ -z "$folders" ] || "$HOME/.local/bin/game-launcher" --folders || true      # a folder for each console; what is there stays as it is
tell "$name $version is installed. Open it from the menu, or run: ~/.local/bin/game-launcher"
