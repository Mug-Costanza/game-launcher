"""All Games 3D test: the Windows version with OpenGL switched on, to see on real Windows whether it works, with a log next to the program.
The first process only writes the log and watches; the second one is All Games. So the log also has how it ended, and what the libraries say. Each line is on the disk at once."""
import ctypes, os, re, sys, threading, time
here = os.path.dirname(os.path.abspath(__file__)); launcher = os.path.join(here, "game-launcher"); top = os.path.dirname(os.path.dirname(os.path.dirname(here))); sys.dont_write_bytecode = True
os.environ["ALL_GAMES_COPY"] = " 3D test"; os.environ["ALL_GAMES_GL"] = "1"; os.environ.pop("ALL_GAMES_NO_GL", None)
DATA = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~/AppData/Local"), "All Games 3D test"); MARK = os.path.join(DATA, "running")      # MARK is left behind if it didn't close by itself

def desktop():
    p = ctypes.c_wchar_p(); f = ctypes.windll.shell32.SHGetKnownFolderPath; f.argtypes = (ctypes.c_char_p, ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p)
    return p.value if f(bytes.fromhex("3accbfb42cdb424cb0297fe99a87c641"), 0, None, ctypes.byref(p)) == 0 else os.path.expanduser("~/Desktop")
class Log:
    def __init__(self):
        self.lock = threading.Lock(); self.f = None; self.t = time.monotonic(); self.elsewhere = ""; self.size = 0
        for n, d in enumerate((top, desktop(), DATA)):
            p = os.path.join(d, "3D test log.txt")
            try:
                if os.path.exists(p): os.replace(p, os.path.join(d, "3D test log (before).txt"))
                self.f = open(p, "w", encoding="utf-8"); self.elsewhere = ("", "on your Desktop", "in the settings folder")[n]; break
            except OSError: continue
        names = {os.environ.get(k, "") for k in ("USERNAME", "COMPUTERNAME", "USERDOMAIN")} | {os.path.basename(os.path.expanduser("~"))}; paths = sorted({top, os.path.expanduser("~"), os.environ.get("USERPROFILE", "")} - {""}, key=len, reverse=True)
        self.hide = [(re.compile(r"[\\/]+".join(map(re.escape, re.split(r"[\\/]+", p))), re.I), "...") for p in paths if len(p) > 3] + [(re.compile(rf"(?<!\w){re.escape(n)}(?!\w)", re.I), "...") for n in names if len(n) > 1]
    def __call__(self, text):
        for r, to in self.hide: text = r.sub(to, text)
        with self.lock:
            if not self.f or self.size > 2000000: return
            line = f"{time.monotonic() - self.t:7.1f}  {text}\n"; self.size += len(line)
            try: self.f.write(line); self.f.flush(); os.fsync(self.f.fileno())
            except OSError: pass

def watch():
    import msvcrt, platform, subprocess
    os.makedirs(DATA, exist_ok=True); one = open(os.path.join(DATA, "one"), "w"); args = [sys.executable, "-X", "utf8", "-I", os.path.abspath(__file__), "--here"]
    try: msvcrt.locking(one.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError: sys.exit(subprocess.call(args))                            # it is open already: that window comes to the front, and its log goes on
    log = Log(); unclean = os.path.exists(MARK); shift = ctypes.windll.user32.GetAsyncKeyState(0x10) & 0x8000; w = sys.getwindowsversion(); log(f"All Games 3D test, started {time.strftime('%Y-%m-%d %H:%M:%S')}"); log(f"Windows {w.major}.{w.minor} build {w.build}, {platform.machine()}")
    if unclean: log("The last time it didn't close by itself.")
    simple = "last" if unclean else "shift" if shift else ""; open(MARK, "w").close()
    p = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=os.environ | {"TEST_3D_SIMPLE": simple, "TEST_3D_LOG": log.elsewhere}); ctypes.windll.user32.AllowSetForegroundWindow(p.pid); beat = [time.monotonic(), False, False]
    def read():
        for b in p.stderr:
            t = b.decode("utf-8", "replace").rstrip()
            if t == "3D: alive":
                if beat[1]: log("It answers again.")
                beat[:] = time.monotonic(), False, True; continue
            if t: log(t[4:] if t.startswith("3D: ") else "    " + t)
    r = threading.Thread(target=read, daemon=True); r.start()
    while p.poll() is None:
        time.sleep(.2)
        if beat[2] and not beat[1] and time.monotonic() - beat[0] > 6: beat[1] = True; log("It hasn't answered for 5 seconds (frozen, or the PC was asleep).")
    r.join(2); code = p.returncode & 0xFFFFFFFF
    log("Closed normally." if not code else f"It ended by itself, code 0x{code:08X}.")
    if not code:
        try: os.remove(MARK)
        except OSError: pass
    log("End of the log.")
    if code: ctypes.windll.user32.MessageBoxW(None, "All Games 3D test ended by itself. The log says more: \"3D test log.txt\", " + (log.elsewhere or "beside the program") + ".", "All Games 3D test", 0x30)

def note(*a):
    try: os.write(2, ("3D: " + " ".join(map(str, a)).replace("\n", "\n    ") + "\n").encode("utf-8", "replace"))
    except OSError: pass

def games():
    """All Games itself, with looks at what OpenGL does and at what is really on the screen."""
    import collections, faulthandler, importlib.machinery, importlib.util, traceback
    faulthandler.enable(2); sys.argv = [os.path.abspath(__file__)]; sys.stderr = sys.stdout = None                   # its own messages go to its settings folder, as in the normal version
    l = importlib.machinery.SourceFileLoader("game_launcher", launcher); m = importlib.util.module_from_spec(importlib.util.spec_from_loader("game_launcher", l)); sys.modules["game_launcher"] = m; l.exec_module(m); GLib, Gdk, Gtk = m.GLib, m.Gdk, m.Gtk
    class Both:                                                                # what it says about OpenGL is for the log too
        def __init__(self, f): self.f = f; self.line = ""
        def write(self, t):
            *whole, self.line = (self.line + t).split("\n"); [note(x) for x in whole if "OpenGL" in x]; return self.f.write(t) if self.f else len(t)
        def flush(self): self.f and self.f.flush()
        def __getattr__(self, n): return getattr(self.f, n)
    sys.stderr = Both(sys.stderr); wrong = lambda *a: note("Error in Python:", "".join(traceback.format_exception(*a)).strip()); sys.excepthook = wrong; threading.excepthook = lambda a: wrong(a.exc_type, a.exc_value, a.exc_traceback)
    simple = os.environ.get("TEST_3D_SIMPLE"); elsewhere = os.environ.get("TEST_3D_LOG"); building = [True]; m.with_gl = lambda: not (building[0] and simple)
    note(f"GTK {Gtk.get_major_version()}.{Gtk.get_minor_version()}.{Gtk.get_micro_version()}, All Games {m.VERSION}")

    G = {}
    def gl(name, res, *args):
        if name not in G: f = getattr(ctypes.WinDLL("opengl32"), name); f.restype = res; f.argtypes = args; G[name] = f
        return G[name]
    text = lambda n: (gl("glGetString", ctypes.c_char_p, ctypes.c_uint)(n) or b"?").decode("utf-8", "replace")
    said = set()
    def about(what, area, ok):
        if not ok: note(f"{what}: OpenGL can't be used, drawn the simple way as in the normal version"); return
        c = area.get_context(); s = f"OpenGL {text(0x1F02)} | {text(0x1F00)} | {text(0x1F01)} | shaders {text(0x8B8C)} | asked for {'.'.join(map(str, c.get_version()))}{', legacy' if c.is_legacy() else ''}"
        note(f"{what}: OpenGL is on" + ("" if s in said else ". " + s)); said.add(s)

    W, H = 48, 27
    def drawn(w, h):
        """W by H points of what OpenGL has drawn, from the top."""
        b = ctypes.create_string_buffer(w * h * 4); gl("glPixelStorei", None, ctypes.c_uint, ctypes.c_int)(0x0D05, 1); gl("glReadPixels", None, *[ctypes.c_int] * 4, ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p)(0, 0, w, h, 0x1908, 0x1401, b); r = b.raw; at = lambda x, y: ((h - 1 - y) * w + x) * 4
        return [tuple(r[(i := at(int((x + .5) * w / W), int((y + .5) * h / H))):i + 3]) for y in range(H) for x in range(W)]
    def seen(a):
        """The same points as they are on the screen."""
        u, g = ctypes.WinDLL("user32"), ctypes.WinDLL("gdi32"); v = ctypes.c_void_p; u.GetDC.restype = v; u.GetDC.argtypes = (v,); u.ReleaseDC.argtypes = (v, v); u.ClientToScreen.argtypes = (v, v); g.GetPixel.argtypes = (v, ctypes.c_int, ctypes.c_int); g.GetPixel.restype = ctypes.c_uint
        for n, res, args in (("CreateCompatibleDC", v, (v,)), ("CreateCompatibleBitmap", v, (v, ctypes.c_int, ctypes.c_int)), ("SelectObject", v, (v, v)), ("DeleteObject", ctypes.c_int, (v,)), ("DeleteDC", ctypes.c_int, (v,)), ("SetStretchBltMode", ctypes.c_int, (v, ctypes.c_int)), ("StretchBlt", ctypes.c_int, (v, *[ctypes.c_int] * 4, v, *[ctypes.c_int] * 4, ctypes.c_uint))): f = getattr(g, n); f.restype = res; f.argtypes = args
        win = a.get_toplevel(); x, y = a.translate_coordinates(win, 0, 0); s = a.get_scale_factor(); d = win.get_window(); ox = oy = 0
        p = (ctypes.c_long * 2)(int((x + ox) * s), int((y + oy) * s)); u.ClientToScreen(m.window_id(d), p); screen = u.GetDC(None); mem = g.CreateCompatibleDC(screen); bmp = g.CreateCompatibleBitmap(screen, W, H); old = g.SelectObject(mem, bmp)
        try: g.SetStretchBltMode(mem, 3); ok = g.StretchBlt(mem, 0, 0, W, H, screen, p[0], p[1], a.get_allocated_width() * s, a.get_allocated_height() * s, 0xCC0020); c = [g.GetPixel(mem, i, j) for j in range(H) for i in range(W)]
        finally: g.SelectObject(mem, old); g.DeleteObject(bmp); g.DeleteDC(mem); u.ReleaseDC(None, screen)
        return [(q & 255, q >> 8 & 255, q >> 16 & 255) for q in c] if ok else None
    light = lambda pts: f"{sum(max(p) > 24 for p in pts) / len(pts):.0%} lit, brightest {max(map(max, pts))}"

    class Look:
        """Counts the pictures of one part, and compares now and then what was drawn with what is on the screen."""
        def __init__(self, what, plain): self.what = what; self.plain = plain; self.times = collections.deque(maxlen=3000); self.cost = 0.; self.want = False; self.name = what; self.tries = 0; self.bad = 0
        def frame(self, w, area, real, *k):
            t = time.perf_counter(); r = real(w, area, *k); now = time.perf_counter(); self.times.append(now); self.cost = max(self.cost, now - t)
            if self.want and w.gl:
                self.want = False
                try:
                    s = area.get_scale_factor(); pts = drawn(area.get_allocated_width() * s, area.get_allocated_height() * s); e = gl("glGetError", ctypes.c_uint)(); e and note(f"{self.name}: OpenGL error 0x{e:04X}"); GLib.timeout_add(120, self.compare, w, area, pts)
                except Exception: wrong(*sys.exc_info())
            return r
        def compare(self, w, area, pts):
            try:
                if w.area is not area or not area.get_mapped() or not area.get_toplevel().is_active(): return False
                on = seen(area)
                if not on: note(f"{self.name}: drawn {light(pts)}; the screen can't be read"); return False
                other = sum(max(abs(a - b) for a, b in zip(p, q)) > 60 for p, q in zip(pts, on)) / len(pts); black = max(map(max, on)) < 12 and max(map(max, pts)) > 60; self.bad = self.bad + 1 if black else 0
                note(f"{self.name}: drawn {light(pts)}; on the screen {light(on)}; {other:.0%} differs" + (" (BLACK ON THE SCREEN)" if black else ""))
                if self.bad == 2: self.bad = 0; note(f"{self.name}: stays black, so it goes on the simple way"); self.plain(w)
                elif black: self.ask(w, 1500)
            except Exception: wrong(*sys.exc_info())
            return False
        def ask(self, w, wait):
            def now():
                if w.gl and w.area and w.area.get_mapped(): self.want = True; w.area.queue_render()
                return False
            GLib.timeout_add(wait, now)
        def pace(self):
            t = list(self.times); self.times.clear(); cost, self.cost = self.cost, 0.
            if len(t) > 5: gaps = sorted(b - a for a, b in zip(t, t[1:])); note(f"{self.name}: {(len(t) - 1) / (t[-1] - t[0]):.0f} pictures a second, usual gap {gaps[len(gaps) // 2] * 1000:.0f} ms, longest {gaps[-1] * 1000:.0f} ms, longest drawing {cost * 1000:.0f} ms")
    def shelf_plain(s):
        if isinstance(s.area, Gtk.GLArea): a = s.area; s.holder.remove(a); s.use_cairo()
    looks = {m.Covers: Look("Moving views", shelf_plain), m.Saver: Look("Screensaver", lambda s: s.on and s.glass(True))}
    def wrap(cls, name, make): real = getattr(cls, name); setattr(cls, name, make(real))
    for cls, look in looks.items():
        wrap(cls, "render", lambda real, look=look: lambda s, a, *k: look.frame(s, a, real, *k))
        def ready(real, look=look):
            def f(s, a):
                note(f"{look.what}: switching OpenGL on"); r = real(s, a)
                try: about(look.what, a, s.gl and not a.get_error())
                except Exception: wrong(*sys.exc_info())
                return r
            return f
        wrap(cls, "ready", ready)
    saver = looks[m.Saver]
    def start(real):
        def f(s, *k):
            r = real(s, *k)
            if r:
                n = len(s.games); saver.name = "Screensaver, " + ("Wall" if s.wall else "Wide pictures"); saver.times.clear(); saver.bad = 0; run = s.run; note(f"{saver.name}: starts with {n} games" + (" (the Wall needs 7)" if s.app.scene == "wall" and n < 7 else "")); s.wait = 0
                def tick():
                    if not s.on or s.run != run: return False
                    s.wait += 1
                    if s.wait in (2, 6) or not s.wait % 20: saver.ask(s, 1000)
                    if s.wait in (1, 3) or not s.wait % 10: saver.pace()
                    return True
                GLib.timeout_add(2000, tick)
            return r
        return f
    def back(what, again=0):
        """After OpenGL: is the rest of the window there again? If not, all of it is drawn once more."""
        try:
            w = app.win
            if not w.get_mapped() or not w.is_active() or app.saver.on: return False
            on = seen(w); dark = on and sum(max(p) < 12 for p in on) / len(on); note(f"{what}: window {light(on)}, {dark:.0%} black" if on else f"{what}: the screen can't be read")
            if on and dark > .5 and again < 3: note("Much of the window is black: drawing all of it again"); w.queue_draw(); GLib.timeout_add(700, back, what, again + 1)
        except Exception: wrong(*sys.exc_info())
        return False
    wrap(m.Saver, "start", start); wrap(m.Saver, "wake", lambda real: lambda s: (s.on and (saver.pace(), note("Screensaver: ends"), GLib.timeout_add(1500, back, "After the screensaver")), real(s))[1])
    def view(real):
        def f(s, v):
            r = real(s, v); k = looks[m.Covers]; k.pace(); k.name = dict(m.VIEWS).get(v, v); k.bad = 0; simple_now = not isinstance(s.shelf.area, Gtk.GLArea)
            note(f"View: {k.name}" + (", without OpenGL" if v not in m.MOVING else ", drawn the simple way" if simple_now else ""))
            if v in m.MOVING and not simple_now: k.ask(s.shelf, 1500)
            if not simple_now: GLib.timeout_add(2500, back, f"View {k.name}")
            return r
        return f
    wrap(m.Launcher, "look", view)
    app = m.Launcher(); app.register()
    if app.get_is_remote(): app.run([]); return
    try: ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("AllGames3DTest")
    except (OSError, AttributeError): pass
    GLib.timeout_add(1000, lambda: note("alive") or True)
    def opened():
        w = app.win
        if not w or not w.get_mapped(): return True
        w.set_title("All Games 3D test"); building[0] = False; d = w.get_display()
        for i in range(d.get_n_monitors()): o = d.get_monitor(i); g = o.get_geometry(); note(f"Screen {i + 1}: {g.width}x{g.height}, scale {o.get_scale_factor()}, {o.get_refresh_rate() / 1000:.0f} Hz")
        note(f"Window: {w.get_allocated_width()}x{w.get_allocated_height()}, view {dict(m.VIEWS).get(app.view, app.view)}")
        if app.view in m.MOVING and isinstance(app.shelf.area, Gtk.GLArea): k = looks[m.Covers]; k.name = dict(m.VIEWS)[app.view]; k.ask(app.shelf, 1500)
        text = {"last": "The last time, it didn't close by itself. So this time the moving views are drawn the simple way. The screensaver still uses OpenGL. The next start has all of it again.", "shift": "Shift was held, so the moving views are drawn the simple way this time. The screensaver still uses OpenGL."}.get(simple, "")
        w.connect("window-state-event", lambda _w, e: note("Window:", " ".join(e.new_window_state.value_nicks) or "normal") or False); w.connect("unmap", lambda *_: note("Window: hidden")); w.connect("map", lambda *_: note("Window: shown"))
        if simple: note("Moving views: drawn the simple way this time, " + ("because the last run didn't close by itself" if simple == "last" else "because Shift was held"))
        if elsewhere: text += f"\n\nThe log couldn't be written next to the program. It is {elsewhere}: 3D test log.txt"
        if text: app.panel.open("3D test", [[app.update_choice("OK", app.panel.close)]], text.strip(), wide=560)
        return False
    GLib.timeout_add(300, opened); app.run([])

if __name__ == "__main__":
    if sys.argv[1:] == ["--here"]:
        try: games()
        except Exception: import traceback; note("Error in Python:", traceback.format_exc().strip()); sys.exit(1)
    elif sys.argv[1:]: exec(compile(open(launcher, encoding="utf-8").read(), launcher, "exec"), {"__name__": "__main__", "__file__": launcher})      # its helpers: the card, the saves, coming back
    else: watch()
