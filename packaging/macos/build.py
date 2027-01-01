#!/usr/bin/env python3
"""Builds the Mac download on a Mac:  build.py VERSION WORK OUT.  Python and GTK are inside, for both kinds of processor, so nothing has to be installed first.
Needs Xcode's command line tools and Python 3.14 or later with PyGObject and Pillow; WORK keeps the downloads. Nobody's certificate is used: the programs only get the seal without a name ("ad hoc") that a Mac with an Apple processor asks of every program."""
import concurrent.futures, getpass, glob, hashlib, io, json, os, plistlib, re, shutil, struct, subprocess, sys, tarfile, time, urllib.request, zipfile
from compression import zstd
version, work, out = sys.argv[1], *map(os.path.abspath, sys.argv[2:4]); here = os.path.dirname(os.path.abspath(__file__)); repo = os.path.dirname(os.path.dirname(here)); ARCHS = {"osx-arm64": "arm64", "osx-64": "x86_64"}
run = lambda *a, **k: subprocess.run(a, check=True, **k); text = lambda *a: run(*a, capture_output=True, text=True).stdout
def each(f, l):
    with concurrent.futures.ThreadPoolExecutor(6) as pool: return list(pool.map(f, l))
def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f: f.write(data if isinstance(data, bytes) else data.encode())
def read(path):
    with open(path, "rb") as f: return f.read()

# --- the packages: downloaded once, and checked each time
packs = [l.split() for l in open(here + "/packages.txt") if l.strip() and l[0] != "#"]; os.makedirs(work + "/pkgs", exist_ok=True)
def fetch(p):
    url, want = p; f = work + "/pkgs/" + "_".join(url.split("/")[-2:])
    for t in range(4):
        try:
            if not os.path.exists(f):
                with urllib.request.urlopen(url, timeout=30) as r: put(f + ".part", r.read())
                os.replace(f + ".part", f)
            break
        except OSError:
            if t == 3: raise
            time.sleep(2)
    if hashlib.sha256(read(f)).hexdigest() != want: os.remove(f); sys.exit(f"wrong checksum: {url}")
    return f
files = each(fetch, packs); info = {}; owner = {}; changed = []; seal = lambda f: run("codesign", "--force", "--sign", "-", f, stderr=subprocess.DEVNULL); shutil.rmtree(work + "/x", ignore_errors=True)
def neutral(b, old, new, binary):
    """The builder's folder in a file, replaced. In a program the text keeps its length, filled up with zeros."""
    return re.sub(re.escape(old) + rb"([^\0]*)", lambda m: (new + m[1]).ljust(len(m[0]), b"\0"), b) if binary else b.replace(old, new)
for f in files:
    sub, name = os.path.basename(f).split("_", 1); z = zipfile.ZipFile(f); parts = {n.split("-")[0]: tarfile.open(fileobj=io.BytesIO(zstd.decompress(z.read(n)))) for n in z.namelist() if n.endswith(".tar.zst")}
    meta = json.load(parts["info"].extractfile("info/index.json")); marks = {p["_path"]: p for p in json.load(parts["info"].extractfile("info/paths.json"))["paths"] if p.get("prefix_placeholder")}
    lic = {m.name[len("info/licenses/"):]: parts["info"].extractfile(m).read() for m in parts["info"] if m.isfile() and m.name.startswith("info/licenses/")}
    for a in ARCHS if sub == "noarch" else [sub]:
        info.setdefault(meta["name"], {})[a] = meta["version"]; to = f"{work}/x/{a}"; os.makedirs(to, exist_ok=True); parts["pkg"].extractall(to, filter="tar"); info[meta["name"]].update(license=meta.get("license", ""), texts=lic)
        for m in parts["pkg"].getnames(): owner[m] = meta["name"]
        for p, d in marks.items():
            if os.path.isfile(f"{to}/{p}"): b = read(f"{to}/{p}"); put(f"{to}/{p}", neutral(b, d["prefix_placeholder"].encode(), b"/etc" if meta["name"] == "openssl" else b"/usr/share/all-games", d["file_mode"] == "binary")); b[:4] in (b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe") and not os.path.islink(f"{to}/{p}") and changed.append(f"{to}/{p}")      # both are places that only the system can write to. OpenSSL then reads the Mac's own list of certificates, /etc/ssl/cert.pem
each(seal, changed)                                                           # a changed program doesn't start before it is sealed again
if odd := {n: d for n, d in info.items() if d.get("osx-arm64") != d.get("osx-64")}: sys.exit(f"Not the same for both processors: {odd}")

# --- the runtime: Python without what only developers need, and of GTK what these two programs ask for
A, B = (f"{work}/x/{a}" for a in ARCHS); top = f"{work}/package/All Games {version}"; app = top + "/All Games.app/Contents"; res = app + "/Resources"; shutil.rmtree(work + "/package", ignore_errors=True); os.makedirs(res); os.makedirs(app + "/MacOS")
py = os.path.basename(next(iter(glob.glob(A + "/lib/python3.*[0-9]"))))
no = shutil.ignore_patterns("test", "tests", "idlelib", "tkinter", "turtledemo", "ensurepip", "lib2to3", "pydoc_data", "config-*", "*.a", "*.pc", "__pycache__", "_tkinter*", "_test*", "_ctypes_test*", "_curses*", "curses", "readline*", "xxlimited*", "xxsubtype*", "_xxtestfuzz*", "*.pyi", "include", "venv", "pip*", "*.dist-info", "_sysconfigdata*", "wsgiref", "dbm", "_dbm*", "turtle.py", "_lsprof*", "cProfile.py")
shutil.copytree(f"{A}/lib/{py}", f"{res}/lib/{py}", ignore=no)
for d in ("share/glib-2.0/schemas", "share/icons/Adwaita", "share/themes", "lib/gdk-pixbuf-2.0", "lib/gtk-3.0/3.0.0/immodules"):
    if os.path.isdir(f"{A}/{d}"): shutil.copytree(f"{A}/{d}", f"{res}/{d}", ignore=shutil.ignore_patterns("*.a", "*.la", "cursors", "*.dtd"))
put(res + "/share/icons/hicolor/index.theme", "[Icon Theme]\nName=Hicolor\nComment=Fallback icon theme\nHidden=true\nDirectories=\n")
code = "".join(open(f"{repo}/bin/{n}", encoding="utf-8").read() for n in ("game-launcher", "game-artwork")); tl = {os.path.basename(x)[:-8]: x for x in glob.glob(A + "/lib/girepository-1.0/*.typelib")}
want = set(re.findall(r'require_version\("(\w+)"', code)) | {n for l in re.findall(r"from gi\.repository import ([\w, ]+)", code) for n in l.split(", ")} | {"GLib", "GObject", "Gio", "GLibUnix", "GioUnix"}; todo = [t for t in tl if t.split("-")[0] in want]; libs = set()
while todo:
    t = todo.pop()
    if not os.path.exists(f"{res}/lib/girepository-1.0/{t}.typelib"): b = read(tl[t]); put(f"{res}/lib/girepository-1.0/{t}.typelib", b); libs |= set(map(bytes.decode, re.findall(rb"[\w.+-]+\.dylib", b))); o = struct.unpack_from("<I", b, 36)[0]; todo += [d for d in b[o:b.index(b"\0", o)].decode().split("|") if d and o and d in tl]
machos = [os.path.relpath(x, res) for x in glob.glob(res + "/lib/**/*", recursive=True) if x.endswith((".so", ".dylib"))]; todo = machos + [f"lib/{l}" for l in libs] + [f"lib/lib{py}.dylib"]; done = set()
while todo:
    f = todo.pop()
    if f in done: continue
    if not os.path.exists(f"{A}/{f}"): sys.exit(f"{f} is asked for and isn't there")
    done.add(f)
    for l in text("otool", "-L", f"{A}/{f}").split("\n")[1:]:
        l = l.strip().split(" (")[0]
        if l.startswith("@") and os.path.basename(l) != os.path.basename(f): todo.append("lib/" + os.path.basename(l))
        elif l and not l.startswith(("/usr/lib/", "/System/", "@")) and os.path.basename(l) != os.path.basename(f): sys.exit(f"{f} asks for {l}, which other Macs don't have")
def join(f): os.makedirs(os.path.dirname(f"{res}/{f}"), exist_ok=True); os.path.lexists(f"{res}/{f}") and os.remove(f"{res}/{f}"); run("lipo", "-create", os.path.realpath(f"{A}/{f}"), os.path.realpath(f"{B}/{f}"), "-output", f"{res}/{f}"); os.chmod(f"{res}/{f}", 0o755)
both = [x for a in ARCHS.values() for x in ("-arch", a)]; each(join, sorted(done))
# ICU's data for all languages is 67 MB, and only SQLite's and libxml2's parts that nothing here uses ask for it. This is ICU's own empty stand-in for it (its stubdata.cpp)
STUB = "#include <stdint.h>\nconst struct { uint16_t head; uint8_t m1, m2; uint16_t size, r; uint8_t big, family, wide, r2, kind[4], v[4], d[4]; char pad[8]; uint32_t count, r3; int none[4]; } %s = { 32, 0xda, 0x27, 20, 0, 0, 0, 2, 0, { 0x54, 0x6f, 0x43, 0x50 }, { 1 }, { 0 }, { 0 }, 0, 0, { 0 } };\n"
for f in glob.glob(res + "/lib/libicudata.*.dylib"):
    n = re.search(r"libicudata\.(\d+)\.dylib$", f)[1]; put(work + "/stub.c", STUB % f"icudt{n}_dat"); run("clang", *both, "-mmacosx-version-min=11.0", "-dynamiclib", work + "/stub.c", "-o", f, "-install_name", f"@rpath/libicudata.{n}.dylib", "-compatibility_version", n, "-current_version", n)
run("glib-compile-schemas" if shutil.which("glib-compile-schemas") else A + "/bin/glib-compile-schemas", res + "/share/glib-2.0/schemas")
def listed(tool, folder, cache, inside):
    """GTK's lists of its parts, made by its own tool, with places inside the app."""
    l = run(f"{A}/bin/{tool}", *sorted(glob.glob(f"{A}/{folder}/*.so") + glob.glob(f"{A}/{folder}/*.dylib")), capture_output=True, text=True).stdout; l = "\n".join(x for x in l.split("\n") if not x.startswith("#")); put(f"{res}/{cache}", re.sub(r'"(?:[^"\n]*/)?lib/(g[^"\n]*\.(?:so|dylib))"', lambda m: f'"{inside}{m[1]}"', l)); return l
assert "svg" in listed("gdk-pixbuf-query-loaders", "lib/gdk-pixbuf-2.0/2.10.0/loaders", "lib/gdk-pixbuf-2.0/2.10.0/loaders.cache", "Resources/lib/")      # GdkPixbuf looks from the folder above the program's
if glob.glob(A + "/lib/gtk-3.0/3.0.0/immodules/*.so"): listed("gtk-query-immodules-3.0", "lib/gtk-3.0/3.0.0/immodules", "lib/gtk-3.0/3.0.0/immodules.cache", "@executable_path/../Resources/lib/")

# --- the list of packages and their licenses: of exactly those that something in here comes from
used = sorted({owner[p] for x in glob.glob(res + "/**/*", recursive=True) if os.path.isfile(x) and (p := os.path.relpath(x, res)) in owner})
put(res + "/share/licenses/PACKAGES.txt", "From https://conda-forge.org (how each is built: https://github.com/conda-forge)\n" + "".join(f"{n} {info[n]['osx-arm64']}  {info[n]['license']}\n" for n in used))
for n in used:
    for f, b in info[n]["texts"].items(): put(f"{res}/share/licenses/{n}/{f}", b)

# --- the two apps
for d in ("bin", "icons", "logos"): os.makedirs(f"{res}/{d}"); [shutil.copyfile(f, f"{res}/{d}/{os.path.basename(f)}") for f in glob.glob(f"{repo}/{d}/*") if os.path.isfile(f)]
for name, prog, ident, more in (("All Games", "game-launcher", "local.allgames.launcher", [f"-I{A}/include/{py}", f"-L{res}/lib", f"-l{py}", "-Wl,-rpath,@executable_path/../Resources/lib"]), ("Game Artwork", "game-artwork", "local.allgames.artwork", ["-DARTWORK"])):
    c = f"{top}/{name}.app/Contents"; os.makedirs(c + "/MacOS", exist_ok=True); os.makedirs(c + "/Resources", exist_ok=True); run(sys.executable, repo + "/packaging/icons.py", f"{repo}/icons/{prog}.svg", c + "/Resources/icon.icns")
    run("clang", *both, "-mmacosx-version-min=11.0", "-Os", "-Wall", "start.c", "-o", f"{c}/MacOS/{name}", "-framework", "CoreFoundation", *more, cwd=here)
    with open(c + "/Info.plist", "wb") as f: plistlib.dump(dict(CFBundleName=name, CFBundleDisplayName=name, CFBundleIdentifier=ident, CFBundleVersion=version, CFBundleShortVersionString=version, CFBundlePackageType="APPL", CFBundleExecutable=name, CFBundleIconFile="icon.icns", CFBundleInfoDictionaryVersion="6.0", LSMinimumSystemVersion="11.0", LSApplicationCategoryType="public.app-category.games", NSHighResolutionCapable=True), f)
each(lambda f: seal(f"{res}/{f}"), sorted(done)); me = app + "/MacOS/All Games"
run(me, "-I", "-X", "utf8", "-m", "compileall", "-q", "--invalidation-mode", "unchecked-hash", "-s", res, "-p", "/", f"{res}/lib/{py}")      # Python's own parts are ready to use; without the builder's folder in them
for name in ("All Games", "Game Artwork"): run("codesign", "--force", "--sign", "-", f"{top}/{name}.app"); run("codesign", "--verify", "--strict", f"{top}/{name}.app")
shutil.copyfile(here + "/README.txt", top + "/README.txt")

# --- does it work, on both processors, with nothing from outside? And does it say who built it?
check = "import cairo, ctypes, gi, plistlib, sqlite3, ssl, sys, xml.etree.ElementTree, zlib; gi.require_version('Gtk', '3.0'); from gi.repository import Gdk, GdkPixbuf, Gio, Gtk, PangoCairo; assert sqlite3.connect(':memory:').execute(\"SELECT upper('a')\").fetchone() == ('A',); assert ssl.create_default_context().cert_store_stats()['x509_ca'] > 50; GdkPixbuf.Pixbuf.new_from_file(sys.argv[1]); assert Gtk.init_check()[0]; Gtk.IconTheme.get_default().load_icon('image-missing', 32, 0); m = Gtk.IMMulticontext(); m.set_context_id('quartz'); m.focus_in(); m.get_preedit_string(); d = ctypes.CDLL(None); d._dyld_get_image_name.restype = ctypes.c_char_p; print(*(d._dyld_get_image_name(i).decode() for i in range(d._dyld_image_count())), sep='\\n')"
for a in ARCHS.values():
    if a == "x86_64" and subprocess.run(["arch", "-x86_64", "/usr/bin/true"], capture_output=True).returncode: print("not tried on Intel: this Mac has no Rosetta"); continue
    got = [l for l in text("arch", "-" + a, me, "-I", "-X", "utf8", "-c", check, repo + "/icons/game-launcher.svg").split("\n") if l]; bad = [l for l in got if not os.path.realpath(l).startswith((os.path.realpath(app), "/usr/lib/", "/System/"))]
    if bad: sys.exit(f"{a} uses files from outside: {bad}")
    print(f"{a}: works, {sum(app in l for l in got)} libraries, all from inside")
mine = () if os.environ.get("GITHUB_ACTIONS") else (getpass.getuser(), os.path.expanduser("~"))      # GitHub's Macs are nobody's, and conda-forge makes its packages on the same kind, with the same user and folder
names = [x.encode() for x in (*mine, work, repo) if len(x) > 3]
if told := [x for x in glob.glob(top + "/**/*", recursive=True, include_hidden=True) if os.path.isfile(x) and any(n.lower() in read(x).lower() for n in names)]: sys.exit(f"The builder's name or folders are in {told[:5]}")
def plain(t): t.uid = t.gid = 0; t.uname = t.gname = ""; t.mtime = int(t.mtime); return t      # nobody's name in the archive
os.makedirs(out, exist_ok=True); name = f"All-Games-{version}-macos.tar.gz"
with tarfile.open(f"{out}/{name}", "w:gz", compresslevel=9) as t: t.add(top, os.path.basename(top), filter=plain)
put(f"{out}/{name}.sha256", f"{hashlib.sha256(read(f'{out}/{name}')).hexdigest()} *{name}\n"); print(f"{out}/{name}", os.path.getsize(f"{out}/{name}") >> 20, "MB")
