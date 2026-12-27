#!/bin/sh
# Starts PROGRAM with Homebrew's Python and GTK. If they are missing it says how to get them; it installs nothing itself.
here=$(cd "$(dirname "$0")/../Resources" && pwd) || exit 1
for bin in ${ALL_GAMES_BREW:-/opt/homebrew/bin /usr/local/bin}; do
    for name in python3.14 python3.15 python3 python3.13; do
        [ -x "$bin/$name" ] || continue
        "$bin/$name" -I -c 'import gi, cairo; gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0"); from gi.repository import Gdk, Gtk' 2>/dev/null || continue
        exec "$bin/$name" -I -X utf8 "$here/bin/PROGRAM" "$@"
    done
done
command='brew install gtk+3 pygobject3 adwaita-icon-theme python@3.14'
answer=$(osascript - "$command" <<'END'
on run argv
    set t to "All Games needs GTK and Python from Homebrew. Open Terminal and run:" & return & return & item 1 of argv & return & return & "If you don't have Homebrew yet, get it from brew.sh first. Then open All Games again."
    return button returned of (display dialog t with title "All Games" buttons {"Close", "Copy Command"} default button "Copy Command" with icon caution)
end run
END
)
[ "$answer" != "Copy Command" ] || printf %s "$command" | pbcopy
