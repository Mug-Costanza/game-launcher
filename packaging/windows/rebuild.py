#!/usr/bin/env python3
"""Makes the Windows setup file and zip again on Windows itself, after bin/game-launcher or bin/game-artwork changed.
    rebuild.py OLD.zip WORK OUT      OLD.zip: a zip that build.py made, All-Games-VERSION-windows.zip; WORK keeps NSIS and the unpacked files
It takes Python, GTK and the two .exe from the old zip and only puts the two programs, their ready-made code, start.py, the logos and the icons in anew.
So it is for changes to the programs. A new GTK or Python, a changed start.c or a new icon need build.py on Linux.
Needs Python 3.8 or later, tar and zstd (Git for Windows has tar; zstd is at github.com/facebook/zstd) and, for the zip, 7-Zip."""
import glob, os, re, shutil, subprocess, sys, zipfile
old, work, out = map(os.path.abspath, sys.argv[1:4]); here = os.path.dirname(os.path.abspath(__file__)); repo = os.path.dirname(os.path.dirname(here)); run = lambda *a, **k: subprocess.run(a, check=True, **k)
version = re.search(r'^VERSION = "([\d.]+)"', open(repo + "/bin/game-launcher", encoding="utf-8").read(), re.M)[1]
nsis = work + "/tools/ucrt64/bin/makensis.exe"
if not os.path.exists(nsis): run(sys.executable, here + "/fetch-msys2.py", work + "/pkgs", work + "/tools", "nsis")
pack = work + "/package"; top = pack + "/All Games"; app = top + "/app"; rt = top + "/runtime"
shutil.rmtree(pack, ignore_errors=True)
with zipfile.ZipFile(old) as z: z.extractall(pack)
assert os.path.exists(rt + "/bin/python.exe") and os.path.exists(top + "/All Games.exe"), "that zip has no All Games in it"
shutil.rmtree(app + "/bin/__pycache__", ignore_errors=True)
shutil.rmtree(rt + "/share/icons/hicolor", ignore_errors=True); os.makedirs(rt + "/share/icons/hicolor"); open(rt + "/share/icons/hicolor/index.theme", "w").write("[Icon Theme]\nName=Hicolor\nComment=Fallback icon theme\nHidden=true\nDirectories=\n")      # GTK opens every folder of this theme at each start: 705 of them, with nothing in them that is used, took half a second
for n in ("game-launcher", "game-artwork"): shutil.copy(f"{repo}/bin/{n}", app + "/bin")
shutil.copy(here + "/start.py", app + "/bin")
for d in ("logos", "icons"):                                                  # what is new or changed; the .ico files that build.py drew stay
    for f in glob.glob(f"{repo}/{d}/*"): shutil.copy(f, f"{app}/{d}")
for n in ("game-launcher", "game-artwork"): run(rt + "/bin/python.exe", "-I", "-B", "-c", f"import py_compile as p; p.compile('{n}', doraise=True, invalidation_mode=p.PycInvalidationMode.CHECKED_HASH)", cwd=app + "/bin")      # as build.py does
assert len(glob.glob(app + "/bin/__pycache__/*.pyc")) == 2
said = subprocess.run([rt + "/bin/python.exe", "-I", "-B", "-X", "utf8", app + "/bin/start.py", app + "/bin/game-launcher", "--version"], capture_output=True, text=True).stdout.strip(); assert said == version, f"the packed program says {said!r}, not {version}"
assert not glob.glob(rt + "/**/__pycache__", recursive=True), "Python left its own ready-made code in the package"
os.makedirs(out, exist_ok=True); setup = f"{out}/All-Games-windows-setup.exe"; z = f"{out}/All-Games-{version}-windows.zip"
win = lambda p: p.replace("/", "\\"); run(nsis, "/V2", "/DVERSION=" + version, "/DFILES=" + win(top), "/DOUTPUT=" + win(setup + ".new"), win(here + "/installer.nsi")); os.replace(setup + ".new", setup)
seven = shutil.which("7z") or next((f for f in (os.environ.get("ProgramFiles", "") + "/7-Zip/7z.exe",) if os.path.exists(f)), None)
if seven: run(seven, "a", "-tzip", "-mx=9", "-mfb=258", "-mpass=15", "-bso0", "-bsp0", z + ".new", "All Games", cwd=pack); os.replace(z + ".new", z)
print(f"All Games {version}: {setup} ({os.path.getsize(setup) >> 20} MB)" + (f" and {z} ({os.path.getsize(z) >> 20} MB)" if seven else "; no 7-Zip, so no zip"))
