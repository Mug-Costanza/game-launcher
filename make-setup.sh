#!/bin/bash
# Makes every file of a release for Linux in dist/: All-Games.deb for Mint, Ubuntu and Debian, AllGames-Setup for the others, and their checksums.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p dist; out=dist/AllGames-Setup
version=$(sed -n 's/^VERSION = "\([0-9.]*\)".*/\1/p' bin/game-launcher); [ -n "$version" ] || { echo "No VERSION in bin/game-launcher."; exit 1; }
command -v dpkg-deb >/dev/null || { echo "This takes dpkg-deb, from the package dpkg."; exit 1; }

# --- the package
umask 022; export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct 2>/dev/null || date +%s); p=$(mktemp -d dist/package-XXXXXX); trap 'rm -rf "$p"' EXIT; chmod 755 "$p"
fill() { sed -e "s/@VERSION@/$version/; s/@DATE@/$(date -u -d "@$SOURCE_DATE_EPOCH" +%F)/; s/@SIZE@/$(du -sk "$p" | cut -f1)/" "package/$1" > "$p/$2"; chmod 644 "$p/$2"; }
mkdir -p "$p"/DEBIAN "$p"/usr/{bin,lib/systemd/user} "$p"/usr/share/{applications,metainfo,doc/all-games,game-launcher/logos,icons/hicolor/scalable/apps}
install -m 755 bin/game-launcher bin/game-artwork "$p/usr/bin/"; install -m 644 icons/game-launcher.svg icons/game-artwork.svg "$p/usr/share/icons/hicolor/scalable/apps/"
install -m 644 logos/* "$p/usr/share/game-launcher/logos/"; echo "$version" > "$p/usr/share/game-launcher/package"      # the program knows by this file that it is the package's
install -m 644 systemd/* "$p/usr/lib/systemd/user/"; sed -i 's|%h/.local/bin/|/usr/bin/|' "$p/usr/lib/systemd/user/game-artwork.service"
for f in game-launcher game-artwork; do fill $f.desktop usr/share/applications/$f.desktop; done
fill metainfo.xml usr/share/metainfo/io.github.mug_costanza.GameLauncher.metainfo.xml; fill copyright usr/share/doc/all-games/copyright; fill control DEBIAN/control
(cd "$p" && find usr -type f -print0 | sort -z | xargs -0 md5sum > DEBIAN/md5sums)
dpkg-deb --root-owner-group -Zxz --build "$p" dist/All-Games.deb.new >/dev/null; mv dist/All-Games.deb.new dist/All-Games.deb      # xz, which older systems can read too

# --- the one-file setup
cat > "$out.new" <<'END'
#!/bin/bash
# All Games @VERSION@, setup. Open it with a double-click, or run it in a terminal. Options go to install.sh; "--unpack folder" only unpacks.
set -euo pipefail
skip=$(awk '/^__FILES__$/ { print NR + 1; exit }' "$0")
if [ "${1:-}" = --unpack ]; then mkdir -p "$2"; tail -n +"$skip" "$0" | tar xz -C "$2"; echo "Unpacked to $2"; exit; fi
at=$(mktemp -d "${XDG_CACHE_HOME:-$HOME/.cache}/setup-XXXXXX" 2>/dev/null || mktemp -d); trap 'rm -rf "$at"' EXIT
tail -n +"$skip" "$0" | tar xz -C "$at"; "$at/install.sh" "$@"
exit
__FILES__
END
sed -i "s/@VERSION@/$version/" "$out.new"
tar cz --owner=0 --group=0 --exclude=__pycache__ --exclude=ambience-player bin icons logos systemd install.sh uninstall.sh README.md >> "$out.new"
chmod 755 "$out.new"; mv "$out.new" "$out"; (cd dist && for f in All-Games.deb AllGames-Setup; do sha256sum $f > $f.sha256; done; ls -lh All-Games.deb* AllGames-Setup*)
echo "Version $version. Its release needs the tag v$version and these four files, under exactly these names."
