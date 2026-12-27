#!/usr/bin/env python3
"""Makes the Mac download on any system:  build.py VERSION OUT.  Two small apps that use Homebrew's GTK and Python; nothing is compiled or signed."""
import glob, os, plistlib, shutil, subprocess, sys, tarfile, tempfile
version, out = sys.argv[1], os.path.abspath(sys.argv[2]); here = os.path.dirname(os.path.abspath(__file__)); repo = os.path.dirname(os.path.dirname(here)); os.makedirs(out, exist_ok=True)
with tempfile.TemporaryDirectory(dir=out) as work:
    top = f"{work}/All Games {version}"; os.makedirs(top); shutil.copy(here + "/README.txt", top)
    for name, prog, ident in (("All Games", "game-launcher", "local.allgames.launcher"), ("Game Artwork", "game-artwork", "local.allgames.artwork")):
        c = f"{top}/{name}.app/Contents"; res = c + "/Resources"; os.makedirs(c + "/MacOS")
        for d in ("bin", "icons", "logos"):
            os.makedirs(f"{res}/{d}"); [shutil.copy(f, f"{res}/{d}") for f in glob.glob(f"{repo}/{d}/*") if os.path.isfile(f)]
        subprocess.run([sys.executable, repo + "/packaging/icons.py", f"{repo}/icons/{prog}.svg", res + "/icon.icns"], check=True)
        with open(c + "/MacOS/start", "w") as f: f.write(open(here + "/start.sh").read().replace("PROGRAM", prog))
        os.chmod(c + "/MacOS/start", 0o755)
        with open(c + "/Info.plist", "wb") as f: plistlib.dump(dict(CFBundleName=name, CFBundleDisplayName=name, CFBundleIdentifier=ident, CFBundleVersion=version, CFBundleShortVersionString=version, CFBundlePackageType="APPL", CFBundleExecutable="start", CFBundleIconFile="icon.icns", CFBundleInfoDictionaryVersion="6.0", LSMinimumSystemVersion="11.0", LSApplicationCategoryType="public.app-category.games", NSHighResolutionCapable=True), f)
    def plain(t): t.uid = t.gid = 0; t.uname = t.gname = ""; return t          # nobody's name in the archive
    with tarfile.open(f"{out}/All-Games-{version}-macos.tar.gz", "w:gz") as t: t.add(top, os.path.basename(top), filter=plain)
print(f"{out}/All-Games-{version}-macos.tar.gz", os.path.getsize(f"{out}/All-Games-{version}-macos.tar.gz"))
