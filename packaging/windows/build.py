#!/usr/bin/env python3
"""Builds the Windows zip and installer on Linux, with wine for the Windows tools.
    build.py VERSION WORK OUT [3d]  WORK keeps the downloads and wine's own folder (WORK/wine); 3d: also the test build with OpenGL
Needs wine, zstd, zip, glib-compile-schemas and Python with PyGObject and Pillow; with 7z the zip gets some 3% smaller."""
import glob, os, re, shutil, struct, subprocess, sys
version, work, out = sys.argv[1], *map(os.path.abspath, sys.argv[2:4]); here = os.path.dirname(os.path.abspath(__file__)); repo = os.path.dirname(os.path.dirname(here)); run = lambda *a, **k: subprocess.run(a, check=True, input=b"", **k)      # with an empty pipe to read from, whatever the build itself was started from
for name, packs in (("run", ("gtk3", "python-gobject", "python-cairo", "librsvg", "libarchive")), ("tools", ("gcc", "nsis")), ("film", ("gst-plugins-good", "gst-plugin-gtk", "gst-plugins-bad", "glib-networking"))):
    if not os.path.exists(f"{work}/x/{name}/PACKAGES.txt"): run(sys.executable, here + "/fetch-msys2.py", work + "/pkgs", f"{work}/x/{name}", *packs)
src = work + "/x/run/ucrt64"; film = work + "/x/film/ucrt64"; tools = work + "/x/tools/ucrt64"; top = work + "/package/All Games"; rt = top + "/runtime"
env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")} | {"WINEPREFIX": work + "/wine", "WINEDEBUG": "-all", "WINEDLLOVERRIDES": "mscoree=d;mshtml=d;winemenubuilder.exe=d"}      # no display: nothing can open a window
wine = lambda *a, **k: run("wine", *a, env=env | {"WINEPATH": f"{tools}/bin;{src}/bin"}, **k)
shutil.rmtree(work + "/package", ignore_errors=True); os.makedirs(rt + "/bin")

# --- Python and GTK, without what only developers need
no = shutil.ignore_patterns("test", "tests", "idlelib", "tkinter", "turtledemo", "ensurepip", "lib2to3", "pydoc_data", "config-*", "*.a", "*.pc", "__pycache__", "_tkinter*", "_test*", "_ctypes_test*", "_curses*", "curses", "xxlimited*", "*.pyi", "include")
py = os.path.basename(next(iter(glob.glob(src + "/lib/python3.*")))); shutil.copytree(f"{src}/lib/{py}", f"{rt}/lib/{py}", ignore=no)
# Parts of Python that nothing here imports: tools for developers, mail, a web server, and a second XML library that came along. No file that stays may import one of them, which is checked here on every build
UNUSED = "venv Tools wsgiref dbm __phello__ turtle pickletools mailbox imaplib poplib trace pstats profile cProfile modulefinder compileall symtable timeit tabnanny pyclbr shelve zipapp pty _android_support _apple_support this antigravity __hello__ libxml2 drv_libxml2 libxml2mod _lsprof _xxtestfuzz xxsubtype".split()
for x in (x for d in ("", "lib-dynload/", "site-packages/") for x in glob.glob(f"{rt}/lib/{py}/{d}*") if os.path.basename(x).split(".")[0] in UNUSED): shutil.rmtree(x) if os.path.isdir(x) else os.remove(x)
asks = re.compile(r"^[ \t]*(?:import[ \t]+(?:[\w.]+[ \t]*,[ \t]*)*|from[ \t]+)(%s)\b|(?:import_module|__import__)\(['\"](%s)\b" % (("|".join(map(re.escape, UNUSED)),) * 2), re.M)
for x in glob.glob(f"{rt}/lib/{py}/**/*.py", recursive=True) + [f"{repo}/bin/game-launcher", f"{repo}/bin/game-artwork", here + "/test-3d.py"]:
    if m := asks.search(open(x, encoding="utf-8", errors="replace").read()): sys.exit(f"{x} imports {m[1] or m[2]}, which this build leaves out: take that name out of UNUSED")
# Of the readers for kinds of pictures only SVG's: gdk-pixbuf has all the others built in as well (checked below). Of the icons only Adwaita, where every icon is that GTK's own parts ask for: the programs draw theirs themselves
for d in ("lib/gdk-pixbuf-2.0", "etc/gtk-3.0", "etc/fonts", "share/glib-2.0/schemas", "share/icons/Adwaita", "share/fontconfig", "share/themes", "etc/ssl"):
    if os.path.isdir(f"{src}/{d}"): shutil.copytree(f"{src}/{d}", f"{rt}/{d}", ignore=shutil.ignore_patterns("*.a", "cursors", "libpixbufloader-*"))
os.makedirs(rt + "/share/icons/hicolor"); open(rt + "/share/icons/hicolor/index.theme", "w").write("[Icon Theme]\nName=Hicolor\nComment=Fallback icon theme\nHidden=true\nDirectories=\n")      # GTK opens every folder of this theme at each start: 705 of them, with nothing in them that is used, took half a second
# --- GStreamer, for trailers and sounds: only the plugins that an HLS film with H.264 and AAC needs (isomp4 also saves it as one file), the menu sounds, and videos and sound files of one's own, out of some 240
PLUGINS = "coreelements playback typefindfunctions audioconvert audioresample volume videoconvertscale directsound wasapi2 gtk d3d11 d3d gdkpixbuf soup hls mpegtsdemux isomp4 matroska avi vpx aiff id3demux videoparsersbad audioparsers openh264 faad app audiomixer autodetect wavparse ogg vorbis opus opusparse flac mpg123"
if gone := [p for p in PLUGINS.split() if not os.path.exists(f"{film}/lib/gstreamer-1.0/libgst{p}.dll")]: sys.exit(f"Not in the packages that were downloaded: {' '.join(gone)}. MSYS2 sometimes moves a plugin to a package of its own")
for d, l in (("lib/gstreamer-1.0", [f"libgst{p}.dll" for p in PLUGINS.split()]), ("lib/gio/modules", ["libgioopenssl.dll"])):
    os.makedirs(f"{rt}/{d}", exist_ok=True); [shutil.copy(f"{film}/{d}/{n}", f"{rt}/{d}") for n in l]
# --- the descriptions of libraries for Python (typelibs): what the programs name, what PyGObject loads by itself on Windows, and what those ask for in turn, out of some 40
code = "".join(open(x, encoding="utf-8").read() for x in (f"{repo}/bin/game-launcher", f"{repo}/bin/game-artwork", here + "/test-3d.py")); tl = {os.path.basename(x)[:-8]: x for t in (film, src) for x in glob.glob(t + "/lib/girepository-1.0/*.typelib")}
want = set(re.findall(r'require_version\("(\w+)"', code)) | {n for l in re.findall(r"from gi\.repository import ([\w, ]+)", code) for n in l.split(", ")} | {"GLib", "GObject", "Gio", "GLibWin32", "GioWin32"}; todo = [t for t in tl if t.split("-")[0] in want]; os.makedirs(rt + "/lib/girepository-1.0")
while todo:
    t = todo.pop()
    if not os.path.exists(f"{rt}/lib/girepository-1.0/{t}.typelib"): shutil.copy(tl[t], rt + "/lib/girepository-1.0"); b = open(tl[t], "rb").read(); o = struct.unpack_from("<I", b, 36)[0]; todo += [d for d in b[o:b.index(b"\0", o)].decode().split("|") if d and o]      # its header says which others it needs
def imports(f):
    """Names of the DLLs that a Windows program or library asks for."""
    b = open(f, "rb").read(); pe = struct.unpack_from("<I", b, 60)[0]; n, opt = struct.unpack_from("<H", b, pe + 6)[0], struct.unpack_from("<H", b, pe + 20)[0]; o = pe + 24; sec = [struct.unpack_from("<IIII", b, o + opt + 40 * i + 8) for i in range(n)]
    at = lambda rva: next((rva - v + raw for size, v, rs, raw in sec if v <= rva < v + max(size, rs)), None); found = []
    for entry, step, name in ((1, 20, 12), (13, 32, 4)):                      # ordinary and delayed ones
        p = at(struct.unpack_from("<I", b, o + 112 + 8 * entry)[0])
        while p and (q := struct.unpack_from("<I", b, p + name)[0]): i = at(q); found.append(b[i:b.index(b"\0", i)].decode()); p += step
    return found
dlls = {os.path.basename(f).lower(): f for f in glob.glob(film + "/bin/*.dll") + glob.glob(src + "/bin/*.dll")}
todo = [f"{src}/bin/{n}" for n in ("python.exe", "pythonw.exe", "gdbus.exe", "gspawn-win64-helper.exe", "gspawn-win64-helper-console.exe", "libarchive-13.dll")] + [f for f in glob.glob(rt + "/lib/**/*", recursive=True) if f.endswith((".pyd", ".dll"))]
for t in glob.glob(rt + "/lib/girepository-1.0/*.typelib"): todo += [dlls[n.lower()] for n in map(bytes.decode, re.findall(rb"[\w.+-]+\.dll", open(t, "rb").read())) if n.lower() in dlls]      # what PyGObject loads by name
done = set()
while todo:
    f = todo.pop()
    if f in done: continue
    done.add(f); todo += [dlls[n.lower()] for n in imports(f) if n.lower() in dlls]
    if f.startswith((src, film)): shutil.copy(f, rt + "/bin")
# --- the list of packages and their licenses: of exactly the packages that a file in here comes from
lines = {l.split(" ")[0]: l for t in ("film", "run") for l in open(f"{work}/x/{t}/PACKAGES.txt").read().split("\n")[1:] if l}; owner = {}; texts = {}
for p, l in lines.items():
    for x in subprocess.run(["tar", "--zstd", "-tf", f"{work}/pkgs/mingw-w64-ucrt-x86_64-{p}-{l.split(' ')[1].replace(':', '~')}-any.pkg.tar.zst"], check=True, capture_output=True, text=True).stdout.split("\n"):
        if x.startswith("ucrt64/share/licenses/") and not x.endswith("/"): texts.setdefault(p, []).append(x[7:])
        elif x.startswith("ucrt64/"): owner[x[7:].lower()] = p
used = sorted({owner.get(os.path.relpath(x, rt).lower()) for x in glob.glob(rt + "/**/*", recursive=True) if os.path.isfile(x)} - {None})
open(rt + "/PACKAGES.txt", "w").write(open(work + "/x/run/PACKAGES.txt").readline() + "".join(lines[p] + "\n" for p in used))
for x in (x for p in used for x in texts.get(p, ())): os.makedirs(os.path.dirname(f"{rt}/{x}"), exist_ok=True); shutil.copy(next(t + "/" + x for t in (src, film) if os.path.exists(t + "/" + x)), f"{rt}/{x}")
run("glib-compile-schemas", rt + "/share/glib-2.0/schemas")
loaders = rt + "/lib/gdk-pixbuf-2.0/2.10.0"
with open(work + "/loaders.txt", "w") as f: run("wine", src + "/bin/gdk-pixbuf-query-loaders.exe", env=env, stdout=f)      # a file, as wine's own helpers would keep a pipe open
cache = open(work + "/loaders.txt").read().replace("\r", "")
cache = re.sub(r'^"[^"\n]*[\\/]([^"\\/]+\.dll)"', r'"lib\\\\gdk-pixbuf-2.0\\\\2.10.0\\\\loaders\\\\\1"', "\n".join(x for x in cache.split("\n") if not x.startswith("#")), flags=re.M); assert "svg" in cache
kinds = set(re.findall(r'^"([\w-]+)" \d+ "', cache, re.M)); cache = "\n\n".join(x for x in cache.split("\n\n") if (m := re.match(r'\s*"[^"\n]*\\([^"\\]+\.dll)"', x)) and os.path.exists(f"{loaders}/loaders/{m[1]}")) + "\n\n"; assert "svg" in cache      # an empty line ends each reader, the last one too
open(loaders + "/loaders.cache", "w").write(cache)
run("wine", rt + "/bin/python.exe", "-I", "-B", "-c", "import gi; gi.require_version('GdkPixbuf', '2.0'); from gi.repository import GdkPixbuf; open('kinds.txt', 'w').write(' '.join(f.get_name() for f in GdkPixbuf.Pixbuf.get_formats()))", env=env, cwd=work)      # it writes the file itself: in Ubuntu's wine, Python doesn't start with a file as its output
if kinds - set(open(work + "/kinds.txt").read().split()): sys.exit(f"No reader left for {kinds - set(open(work + '/kinds.txt').read().split())}: gdk-pixbuf no longer has them built in")

# --- the programs
app = top + "/app"; [os.makedirs(f"{app}/{d}") for d in ("bin", "icons", "logos")]
for d in ("bin", "icons", "logos"):
    for f in glob.glob(f"{repo}/{d}/*"): os.path.isfile(f) and shutil.copy(f, f"{app}/{d}")
# The two programs' code is made ready here, with the hash of their text: start.py takes it only if that still fits
shutil.copy(here + "/start.py", app + "/bin"); [wine(rt + "/bin/python.exe", "-I", "-B", "-c", f"import py_compile as p; p.compile('{n}', doraise=True, invalidation_mode=p.PycInvalidationMode.CHECKED_HASH)", cwd=app + "/bin") for n in ("game-launcher", "game-artwork")]; assert len(glob.glob(app + "/bin/__pycache__/*.pyc")) == 2
shutil.copy(here + "/README.txt", top); open(top + "/README.txt", "r+b").write(open(here + "/README.txt", "rb").read().replace(b"\n", b"\r\n"))
os.makedirs(work + "/exe", exist_ok=True)
for name, prog in (("All Games", "game-launcher"), ("Game Artwork", "game-artwork")):
    run(sys.executable, repo + "/packaging/icons.py", f"{repo}/icons/{prog}.svg", f"{app}/icons/{prog}.ico"); shutil.copy(f"{app}/icons/{prog}.ico", work + "/exe/icon.ico"); shutil.copy(here + "/start.c", work + "/exe")
    v = version.replace(".", ","); open(work + "/exe/icon.rc", "w").write(f'1 ICON "icon.ico"\n1 VERSIONINFO\nFILEVERSION {v},0\nPRODUCTVERSION {v},0\nBEGIN\n BLOCK "StringFileInfo"\n BEGIN\n  BLOCK "040904B0"\n  BEGIN\n   VALUE "FileDescription", "{name}"\n   VALUE "ProductName", "All Games"\n   VALUE "FileVersion", "{version}"\n  END\n END\n BLOCK "VarFileInfo"\n BEGIN\n  VALUE "Translation", 0x409, 1200\n END\nEND\n')
    wine(tools + "/bin/windres.exe", "icon.rc", "icon.o", cwd=work + "/exe"); wine(tools + "/bin/gcc.exe", "-Os", "-s", "-Wall", "-municode", "-mwindows", f'-DPROGRAM=L"{prog}"', "start.c", "icon.o", "-o", "start.exe", cwd=work + "/exe"); shutil.copy(work + "/exe/start.exe", f"{top}/{name}.exe")

# --- the downloads
os.makedirs(out, exist_ok=True); z = f"{out}/All-Games-{version}-windows.zip"; os.path.exists(z) and os.remove(z)
pack = lambda z, name: ["7z", "a", "-tzip", "-mx=9", "-mfb=258", "-mpass=15", "-bso0", "-bsp0", z, name] if shutil.which("7z") else ["zip", "-qrX9", z, name]      # the same kind of zip, packed harder
zipped = subprocess.Popen(pack(z, "All Games"), cwd=work + "/package")
win = lambda p: "Z:" + p.replace("/", "\\"); wine(tools + "/bin/makensis.exe", "/V2", "/DVERSION=" + version, "/DFILES=" + win(top), "/DOUTPUT=" + win(f"{out}/All-Games-windows-setup.exe"), win(here + "/installer.nsi"))
assert zipped.wait() == 0
if sys.argv[4:] == ["3d"]:                                                   # the same files in a folder of their own, so that only the program, the read-me and the log are on top
    name = "All Games 3D test"; t = work + "/package3d/" + name; shutil.rmtree(work + "/package3d", ignore_errors=True); os.makedirs(t + "/Files"); [shutil.copytree(f"{top}/{d}", f"{t}/Files/{d}", copy_function=os.link) for d in ("app", "runtime")]
    shutil.copy(here + "/test-3d.py", t + "/Files/app/bin/test-3d"); open(t + "/Read me first.txt", "wb").write(open(here + "/README-3d.txt", "rb").read().replace(b"\n", b"\r\n")); shutil.copy(app + "/icons/game-launcher.ico", work + "/exe/icon.ico"); rc = open(work + "/exe/icon.rc").read().replace('"Game Artwork"', f'"{name}"'); open(work + "/exe/icon.rc", "w").write(rc)
    wine(tools + "/bin/windres.exe", "icon.rc", "icon.o", cwd=work + "/exe"); wine(tools + "/bin/gcc.exe", "-Os", "-s", "-Wall", "-municode", "-mwindows", '-DPROGRAM=L"test-3d"', '-DFILES=L"\\\\Files"', f'-DTITLE=L"{name}"', "start.c", "icon.o", "-o", "start.exe", cwd=work + "/exe"); shutil.copy(work + "/exe/start.exe", f"{t}/{name}.exe")
    z = f"{out}/All-Games-{version}-windows-3D-test.zip"; os.path.exists(z) and os.remove(z); run(*pack(z, name), cwd=work + "/package3d")
subprocess.run([next(f for f in (shutil.which("wineserver"), "/usr/lib/x86_64-linux-gnu/wine/wineserver") if f), "-k"], env=env)      # only the one in WORK
run("sh", "-c", "du -sh \"$1\"; ls -l \"$2\"", "sh", top, out)
