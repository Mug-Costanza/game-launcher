#!/bin/bash
# Installs All Games for the user who runs it. Safe to run again: that updates it. In a terminal it asks there, otherwise in a window.
# --yes: don't ask, also not before installing missing packages. --no-timer: no regular look for missing covers. --no-folders: no folders for the consoles. An update from inside the program uses these.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); name="All Games"; yes=; timer=1; folders=1; share=$HOME/.local/share; version=$(sed -n 's/^VERSION = "\([0-9.]*\)".*/\1/p' "$here/bin/game-launcher")
for a in "$@"; do case $a in --yes) yes=1;; --no-timer) timer=;; --no-folders) folders=;; *) echo "Unknown option: $a"; exit 2;; esac; done
[ "$(id -u)" != 0 ] || { echo "Run this as yourself, without sudo."; exit 1; }
window=; if [ ! -t 0 ] && [ -z "$yes" ] && [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then for w in zenity kdialog; do if command -v $w >/dev/null; then window=$w; break; fi; done; fi
show() { if [ "$window" = zenity ]; then zenity "--$1" --no-markup --width=420 --title="$name" --text="$2" 2>/dev/null; else case $1 in info) set -- --msgbox "$2";; error) set -- --error "$2";; *) set -- --yesno "$2";; esac; kdialog --title "$name" "$@" 2>/dev/null; fi; }
tell() { if [ -n "$window" ]; then show info "$1" || true; else echo "$1"; fi; }
fail() { if [ -n "$window" ]; then show error "$1" || true; else echo "$1" >&2; fi; exit 1; }
ask() { [ -z "$yes" ] || return 0; if [ -n "$window" ]; then show question "$1"; else [ -t 0 ] || return 1; read -rp "$1 [Y/n] " a; [[ ! $a =~ ^[Nn] ]]; fi; }
trap 'fail "$name could not be installed (line $LINENO). Run ./install.sh in a terminal to see why."' ERR

if [ -z "$yes" ] && [ -e /usr/share/game-launcher/package ]; then tell "$name is on this computer already, as a package. Open it from the menu; its Update button gets new versions."; exit; fi

# --- what it needs
works() { /usr/bin/python3 -I -c 'import gi, cairo; gi.require_version("Gtk", "3.0"); gi.require_version("PangoCairo", "1.0"); from gi.repository import Gtk, PangoCairo; gi.require_foreign("cairo")' >/dev/null 2>&1; }
more() { command -v wmctrl >/dev/null && /usr/bin/python3 -I -c 'import gi; gi.require_version("Gst", "1.0"); from gi.repository import Gst; Gst.init(None); f = Gst.ElementFactory.find; raise SystemExit(not (f("gtksink") and f("souphttpsrc")))' >/dev/null 2>&1; }
get=()
if command -v apt-get >/dev/null; then get=(apt-get install -y python3 python3-gi python3-gi-cairo gir1.2-gtk-3.0 wmctrl gir1.2-gstreamer-1.0 gir1.2-gst-plugins-base-1.0 gstreamer1.0-{x,gl,gtk3,plugins-base,plugins-good,plugins-bad,libav})
elif command -v dnf >/dev/null; then get=(dnf install -y python3 python3-gobject python3-cairo gtk3 wmctrl gstreamer1-plugins-{base,good,good-gtk,bad-free})
elif command -v pacman >/dev/null; then get=(pacman -S --needed --noconfirm python python-gobject python-cairo gtk3 wmctrl gst-plugins-{base,good,bad} gst-plugin-gtk gst-libav)
elif command -v zypper >/dev/null; then get=(zypper --non-interactive install python3 python3-gobject python3-gobject-Gdk python3-gobject-cairo typelib-1_0-Gtk-3_0 wmctrl gstreamer-plugins-{base,good,good-gtk,bad}); fi
fetch() { if [ -n "$window" ]; then pkexec "${get[@]}"; else sudo "${get[@]}"; fi; }
if ! works; then
    [ ${#get[@]} -gt 0 ] || fail "$name needs Python 3 with PyGObject, pycairo and GTK 3. Install those with your system's package manager and open this again."
    ask "$name needs a few packages from your system's own software source. Install them now? It asks for your password." || fail "Nothing was installed. $name needs: sudo ${get[*]}"
    fetch && works || fail "The packages could not be installed. Try in a terminal: sudo ${get[*]}"
elif [ -z "$yes" ] && [ ${#get[@]} -gt 0 ] && ! more; then      # it works without these
    if ask "Install the parts for trailers and for switching windows too? It asks for your password. $name also works without them."; then fetch || tell "Those parts could not be installed. $name goes on without them. To try again: sudo ${get[*]}"; fi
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
