#!/usr/bin/env python3
"""Builds the Windows zip and installer on Linux, with wine for the Windows tools.
    build.py VERSION WORK OUT [3d]  WORK keeps the downloads and wine's own folder (WORK/wine); 3d: also the test build with OpenGL
Needs wine, zstd, zip, glib-compile-schemas and Python with PyGObject and Pillow."""
import glob, os, re, shutil, struct, subprocess, sys
version, work, out = sys.argv[1], *map(os.path.abspath, sys.argv[2:4]); here = os.path.dirname(os.path.abspath(__file__)); repo = os.path.dirname(os.path.dirname(here)); run = lambda *a, **k: subprocess.run(a, check=True, **k)
for name, packs in (("run", ("gtk3", "python-gobject", "python-cairo", "librsvg")), ("tools", ("gcc", "nsis")), ("film", ("gst-plugins-good", "gst-plugins-bad", "glib-networking"))):
    if not os.path.exists(f"{work}/x/{name}/PACKAGES.txt"): run(sys.executable, here + "/fetch-msys2.py", work + "/pkgs", f"{work}/x/{name}", *packs)
src = work + "/x/run/ucrt64"; film = work + "/x/film/ucrt64"; tools = work + "/x/tools/ucrt64"; top = work + "/package/All Games"; rt = top + "/runtime"
env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")} | {"WINEPREFIX": work + "/wine", "WINEDEBUG": "-all", "WINEDLLOVERRIDES": "mscoree=d;mshtml=d;winemenubuilder.exe=d"}      # no display: nothing can open a window
wine = lambda *a, **k: run("wine", *a, env=env | {"WINEPATH": f"{tools}/bin;{src}/bin"}, **k)
shutil.rmtree(work + "/package", ignore_errors=True); os.makedirs(rt + "/bin")

# --- Python and GTK, without what only developers need
no = shutil.ignore_patterns("test", "tests", "idlelib", "tkinter", "turtledemo", "ensurepip", "lib2to3", "pydoc_data", "config-*", "*.a", "*.pc", "__pycache__", "_tkinter*", "_test*", "_ctypes_test*", "_curses*", "curses", "xxlimited*")
py = os.path.basename(next(iter(glob.glob(src + "/lib/python3.*")))); shutil.copytree(f"{src}/lib/{py}", f"{rt}/lib/{py}", ignore=no)
for d in ("lib/girepository-1.0", "lib/gdk-pixbuf-2.0", "etc/gtk-3.0", "etc/fonts", "share/glib-2.0/schemas", "share/icons/Adwaita", "share/icons/AdwaitaLegacy", "share/icons/hicolor", "share/fontconfig", "share/licenses", "share/themes", "etc/ssl"):
    if os.path.isdir(f"{src}/{d}"): shutil.copytree(f"{src}/{d}", f"{rt}/{d}", ignore=shutil.ignore_patterns("*.a", "cursors"))
shutil.copy(work + "/x/run/PACKAGES.txt", rt)
# --- GStreamer, for trailers and sounds: only the plugins that an HLS film with H.264 and AAC needs, the menu sounds, and sound files of one's own, out of some 240
PLUGINS = "coreelements playback typefindfunctions audioconvert audioresample volume videoconvertscale directsound wasapi2 gtk d3d11 d3d gdkpixbuf soup hls mpegtsdemux isomp4 id3demux videoparsersbad audioparsers openh264 faad app audiomixer autodetect wavparse ogg vorbis opus opusparse flac mpg123"
for d, l in (("lib/gstreamer-1.0", [f"libgst{p}.dll" for p in PLUGINS.split()]), ("lib/gio/modules", ["libgioopenssl.dll"]), ("lib/girepository-1.0", ["Gst-1.0.typelib", "GstBase-1.0.typelib", "GstVideo-1.0.typelib"])):
    os.makedirs(f"{rt}/{d}", exist_ok=True); [shutil.copy(f"{film}/{d}/{n}", f"{rt}/{d}") for n in l]
def imports(f):
    """Names of the DLLs that a Windows program or library asks for."""
    b = open(f, "rb").read(); pe = struct.unpack_from("<I", b, 60)[0]; n, opt = struct.unpack_from("<H", b, pe + 6)[0], struct.unpack_from("<H", b, pe + 20)[0]; o = pe + 24; sec = [struct.unpack_from("<IIII", b, o + opt + 40 * i + 8) for i in range(n)]
    at = lambda rva: next((rva - v + raw for size, v, rs, raw in sec if v <= rva < v + max(size, rs)), None); found = []
    for entry, step, name in ((1, 20, 12), (13, 32, 4)):                      # ordinary and delayed ones
        p = at(struct.unpack_from("<I", b, o + 112 + 8 * entry)[0])
        while p and (q := struct.unpack_from("<I", b, p + name)[0]): i = at(q); found.append(b[i:b.index(b"\0", i)].decode()); p += step
    return found
dlls = {os.path.basename(f).lower(): f for f in glob.glob(film + "/bin/*.dll") + glob.glob(src + "/bin/*.dll")}
todo = [f"{src}/bin/{n}" for n in ("python.exe", "pythonw.exe", "gdbus.exe", "gspawn-win64-helper.exe", "gspawn-win64-helper-console.exe")] + [f for f in glob.glob(rt + "/lib/**/*", recursive=True) if f.endswith((".pyd", ".dll"))]
for t in glob.glob(rt + "/lib/girepository-1.0/*.typelib"): todo += [dlls[n.lower()] for n in map(bytes.decode, re.findall(rb"[\w.+-]+\.dll", open(t, "rb").read())) if n.lower() in dlls]      # what PyGObject loads by name
done = set()
while todo:
    f = todo.pop()
    if f in done: continue
    done.add(f); todo += [dlls[n.lower()] for n in imports(f) if n.lower() in dlls]
    if f.startswith((src, film)): shutil.copy(f, rt + "/bin")
with open(rt + "/PACKAGES.txt", "a") as o:                                   # what the trailers add, and its licenses
    parts = "gstreamer gst-plugins-base gst-plugins-good gst-plugins-bad gst-plugins-bad-libs orc libsoup3 nghttp2 libpsl libunistring libidn2 nettle openh264 faad2 glib-networking libogg libvorbis opus flac mpg123".split(); o.writelines(l for l in open(work + "/x/film/PACKAGES.txt") if l.split(" ")[0] in parts)
    for p in parts: d = f"/share/licenses/{p}"; os.path.isdir(film + d) and shutil.copytree(film + d, rt + d, dirs_exist_ok=True)
run("glib-compile-schemas", rt + "/share/glib-2.0/schemas")
loaders = rt + "/lib/gdk-pixbuf-2.0/2.10.0"
with open(work + "/loaders.txt", "w") as f: run("wine", src + "/bin/gdk-pixbuf-query-loaders.exe", env=env, stdout=f)      # a file, as wine's own helpers would keep a pipe open
cache = open(work + "/loaders.txt").read().replace("\r", "")
cache = re.sub(r'^"[^"\n]*[\\/]([^"\\/]+\.dll)"', r'"lib\\\\gdk-pixbuf-2.0\\\\2.10.0\\\\loaders\\\\\1"', "\n".join(x for x in cache.split("\n") if not x.startswith("#")), flags=re.M); assert "svg" in cache
open(loaders + "/loaders.cache", "w").write(cache)

# --- the programs
app = top + "/app"; [os.makedirs(f"{app}/{d}") for d in ("bin", "icons", "logos")]
for d in ("bin", "icons", "logos"):
    for f in glob.glob(f"{repo}/{d}/*"): os.path.isfile(f) and shutil.copy(f, f"{app}/{d}")
shutil.copy(here + "/README.txt", top); open(top + "/README.txt", "r+b").write(open(here + "/README.txt", "rb").read().replace(b"\n", b"\r\n"))
os.makedirs(work + "/exe", exist_ok=True)
for name, prog in (("All Games", "game-launcher"), ("Game Artwork", "game-artwork")):
    run(sys.executable, repo + "/packaging/icons.py", f"{repo}/icons/{prog}.svg", f"{app}/icons/{prog}.ico"); shutil.copy(f"{app}/icons/{prog}.ico", work + "/exe/icon.ico"); shutil.copy(here + "/start.c", work + "/exe")
    v = version.replace(".", ","); open(work + "/exe/icon.rc", "w").write(f'1 ICON "icon.ico"\n1 VERSIONINFO\nFILEVERSION {v},0\nPRODUCTVERSION {v},0\nBEGIN\n BLOCK "StringFileInfo"\n BEGIN\n  BLOCK "040904B0"\n  BEGIN\n   VALUE "FileDescription", "{name}"\n   VALUE "ProductName", "All Games"\n   VALUE "FileVersion", "{version}"\n  END\n END\n BLOCK "VarFileInfo"\n BEGIN\n  VALUE "Translation", 0x409, 1200\n END\nEND\n')
    wine(tools + "/bin/windres.exe", "icon.rc", "icon.o", cwd=work + "/exe"); wine(tools + "/bin/gcc.exe", "-Os", "-s", "-Wall", "-municode", "-mwindows", f'-DPROGRAM=L"{prog}"', "start.c", "icon.o", "-o", "start.exe", cwd=work + "/exe"); shutil.copy(work + "/exe/start.exe", f"{top}/{name}.exe")

# --- the downloads
os.makedirs(out, exist_ok=True); z = f"{out}/All-Games-{version}-windows.zip"; os.path.exists(z) and os.remove(z)
zipped = subprocess.Popen(["zip", "-qrX9", z, "All Games"], cwd=work + "/package")
win = lambda p: "Z:" + p.replace("/", "\\"); wine(tools + "/bin/makensis.exe", "/V2", "/DVERSION=" + version, "/DFILES=" + win(top), "/DOUTPUT=" + win(f"{out}/All-Games-windows-setup.exe"), win(here + "/installer.nsi"))
assert zipped.wait() == 0
if sys.argv[4:] == ["3d"]:                                                   # the same files in a folder of their own, so that only the program, the read-me and the log are on top
    name = "All Games 3D test"; t = work + "/package3d/" + name; shutil.rmtree(work + "/package3d", ignore_errors=True); os.makedirs(t + "/Files"); [shutil.copytree(f"{top}/{d}", f"{t}/Files/{d}", copy_function=os.link) for d in ("app", "runtime")]
    shutil.copy(here + "/test-3d.py", t + "/Files/app/bin/test-3d"); open(t + "/Read me first.txt", "wb").write(open(here + "/README-3d.txt", "rb").read().replace(b"\n", b"\r\n")); shutil.copy(app + "/icons/game-launcher.ico", work + "/exe/icon.ico"); rc = open(work + "/exe/icon.rc").read().replace('"Game Artwork"', f'"{name}"'); open(work + "/exe/icon.rc", "w").write(rc)
    wine(tools + "/bin/windres.exe", "icon.rc", "icon.o", cwd=work + "/exe"); wine(tools + "/bin/gcc.exe", "-Os", "-s", "-Wall", "-municode", "-mwindows", '-DPROGRAM=L"test-3d"', '-DFILES=L"\\\\Files"', f'-DTITLE=L"{name}"', "start.c", "icon.o", "-o", "start.exe", cwd=work + "/exe"); shutil.copy(work + "/exe/start.exe", f"{t}/{name}.exe")
    z = f"{out}/All-Games-{version}-windows-3D-test.zip"; os.path.exists(z) and os.remove(z); run("zip", "-qrX9", z, name, cwd=work + "/package3d")
subprocess.run([next(f for f in (shutil.which("wineserver"), "/usr/lib/x86_64-linux-gnu/wine/wineserver") if f), "-k"], env=env)      # only the one in WORK
run("sh", "-c", "du -sh \"$1\"; ls -l \"$2\"", "sh", top, out)
