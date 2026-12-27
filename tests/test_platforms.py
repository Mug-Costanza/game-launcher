#!/usr/bin/python3
"""Pretends to be Linux, a Mac and Windows, with made-up folders in a temporary home, and checks which games are found and how they would start. Starts nothing.
    /usr/bin/python3 tests/test_platforms.py"""
import importlib.machinery, importlib.util, os, plistlib, struct, subprocess, sys, tempfile, unittest, urllib.request
from unittest import mock
sys.dont_write_bytecode = True; REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def put(path, data=b""):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f: f.write(data if isinstance(data, bytes) else data.encode())
def app(path, exe): put(path + "/Contents/Info.plist", plistlib.dumps({"CFBundleExecutable": exe})); put(f"{path}/Contents/MacOS/{exe}")
def steam(top, lib):
    put(top + "/steamapps/libraryfolders.vdf", f'"libraryfolders" {{ "0" {{ "path"\t\t"{lib}" }} }}'); os.makedirs(lib + "/steamapps/common/Star Miner")
    put(lib + "/steamapps/appmanifest_1000.acf", '"AppState" { "appid" "1000" "name" "Star Miner™" "StateFlags" "4" "installdir" "Star Miner" "LastPlayed" "5" }')
    put(lib + "/steamapps/appmanifest_1001.acf", '"AppState" { "appid" "1001" "name" "Not here" "StateFlags" "4" "installdir" "Not here" }')
    put(top + "/userdata/1/config/shortcuts.vdf", b"\0shortcuts\0\0000\0\x02appid\0" + struct.pack("<I", 3000000000) + b"\x01appname\0My Game.exe\0\x01Exe\0x\0\x02LastPlayTime\0" + struct.pack("<I", 7) + b"\x08\x08")
ROMS = {"gc": "Wind Isle (USA).iso", "nes": "Block Hero (USA).nes", "n64": "Canyon (USA).z64", "xbox360": "Halls.iso", "ps2": "Night Drive (USA).iso"}
class Platforms(unittest.TestCase):
    def load(self, platform, env=(), program="game-launcher"):
        """The program as it would be on that system. Mac and Windows paths all have / here."""
        with mock.patch.object(sys, "platform", platform), mock.patch.dict(os.environ, {"HOME": self.home, **dict(env)}):
            l = importlib.machinery.SourceFileLoader("fake", f"{REPO}/bin/{program}"); m = importlib.util.module_from_spec(importlib.util.spec_from_loader("fake", l)); l.exec_module(m); return m
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.home = t.name
        for s, n in ROMS.items(): put(f"{self.home}/Games/ROMs/{s}/{n}", b"x")
    def games(self, m): return {g["name"]: g for g in m.scan()}
    def test_linux(self):
        steam(self.home + "/.steam/steam", self.home + "/lib"); os.makedirs(self.home + "/.local/share/flatpak/app/org.DolphinEmu.dolphin-emu"); m = self.load("linux"); f = self.home + "/Games/ROMs/"
        with mock.patch.object(m, "ROMS", [self.home + "/Games/ROMs"]): g = self.games(m)
        self.assertEqual(g["Star Miner"]["cmd"], ["steam", "steam://rungameid/1000"]); self.assertEqual(g["My Game"]["cmd"], ["steam", f"steam://rungameid/{3000000000 << 32 | 0x02000000}"])
        self.assertEqual(g["Wind Isle"]["cmd"], ["flatpak", "run", "org.DolphinEmu.dolphin-emu", "-b", "-C", "Dolphin.Display.Fullscreen=True", "-e", f + "gc/Wind Isle (USA).iso"])
        self.assertEqual(g["Block Hero"]["cmd"], ["flatpak", "run", "org.libretro.RetroArch", "-f", "-L", self.home + "/.var/app/org.libretro.RetroArch/config/retroarch/cores/mesen_libretro.so", f + "nes/Block Hero (USA).nes"])
        self.assertEqual(g["Halls"]["cmd"][0], self.home + "/.local/bin/xenia"); self.assertNotIn("folder", g["Star Miner"]); self.assertEqual(m.DATA, self.home + "/.local/share/game-launcher"); self.assertEqual(m.program("/x/y", "z"), ["/x/y", "z"])
    def test_mac(self):
        steam(self.home + "/Library/Application Support/Steam", self.home + "/lib"); A = self.home + "/Applications/"; app(A + "Dolphin.app", "Dolphin"); app(A + "PCSX2-v2.4.app", "PCSX2"); app(A + "RetroArch.app", "RetroArch"); app(A + "Roblox.app", "RobloxPlayer")
        cores = self.home + "/Library/Application Support/RetroArch/cores/"; put(cores + "mesen_libretro.dylib"); put(self.home + "/more/snes/Star Knight (USA).sfc"); m = self.load("darwin", {"ALL_GAMES_ROMS": self.home + "/more"}); g = self.games(m); f = self.home + "/Games/ROMs/"
        self.assertEqual(g["Star Miner"]["cmd"], ["open", "steam://rungameid/1000"]); self.assertEqual(g["Star Miner"]["folder"], self.home + "/lib/steamapps/common/Star Miner"); self.assertNotIn("Not here", g); self.assertIn("My Game", g); self.assertNotIn("folder", g["My Game"])
        self.assertEqual(g["Wind Isle"]["cmd"], [A + "Dolphin.app/Contents/MacOS/Dolphin", "-b", "-C", "Dolphin.Display.Fullscreen=True", "-e", f + "gc/Wind Isle (USA).iso"]); self.assertEqual(g["Night Drive"]["cmd"][0], A + "PCSX2-v2.4.app/Contents/MacOS/PCSX2")
        self.assertEqual(g["Block Hero"]["cmd"], [A + "RetroArch.app/Contents/MacOS/RetroArch", "-f", "-L", cores + "mesen_libretro.dylib", f + "nes/Block Hero (USA).nes"]); self.assertIn("mupen64plus_next_libretro.dylib", g["Canyon"]["cmd"][3])
        self.assertNotIn("Halls", g); self.assertIn("Star Knight", g); self.assertEqual(g["Roblox"]["cmd"], [A + "Roblox.app/Contents/MacOS/RobloxPlayer"]); self.assertEqual(m.GUIDE[-1][0], "Esc")
        with mock.patch.object(m, "running", return_value=False): self.assertIsNone(m.trouble(g["Block Hero"])); self.assertIn("needs a core", m.trouble(g["Star Knight"]))
        with mock.patch.object(m, "running", return_value=True): self.assertIn("already open", m.trouble(g["Wind Isle"]))
        ps = "  10    10 S    /bin/sh\n  11    11 S+   " + g["Star Miner"]["folder"] + "/Star.app/Contents/MacOS/star --x\n  12    77 S    dolphin\n  13    78 Z    (gone)\n"
        with mock.patch.object(m.subprocess, "run", return_value=mock.Mock(stdout=ps)):
            for want, kind, ident in ((True, "steam", g["Star Miner"]["folder"]), (False, "steam", self.home + "/lib/steamapps/common/Star"), (True, "own", "77"), (False, "own", "78")): self.assertEqual(m.still_on(kind, ident)(), want)
    def test_windows(self):
        L = self.home + "/AppData/Local"; P = self.home + "/PF"; P86 = self.home + "/PF86"; env = {"LOCALAPPDATA": L, "ProgramFiles": P, "ProgramFiles(x86)": P86, "SystemDrive": self.home + "/C", "APPDATA": self.home + "/AppData/Roaming"}
        steam(P86 + "/Steam", self.home + "/lib"); put(P + "/Dolphin-x64/Dolphin.exe"); put(self.home + "/C/RetroArch-Win64/retroarch.exe"); put(self.home + "/C/RetroArch-Win64/cores/mesen_libretro.dll"); put(self.home + "/Games/Emulators/xenia/xenia_canary.exe"); put(L + "/Programs/PCSX2/pcsx2-qt.exe"); put(self.home + "/Games/Emulators/PrimeHack/Dolphin.exe")
        put(L + "/All Games/rom-folders.txt", "\ufeff# mine\n\"" + self.home + "/more\"\n"); put(self.home + "/more/snes/Star Knight (USA).sfc")
        with mock.patch.object(subprocess, "run"): m = self.load("win32", env)
        with mock.patch.dict(os.environ, env):
            g = self.games(m); f = self.home + "/Games/ROMs/"
            self.assertEqual(g["Star Miner"]["cmd"], [P86 + "/Steam/steam.exe", "steam://rungameid/1000"]); self.assertEqual(g["My Game"]["cmd"][1], f"steam://rungameid/{3000000000 << 32 | 0x02000000}")
            self.assertEqual(g["Wind Isle"]["cmd"], [P + "/Dolphin-x64/Dolphin.exe", "-b", "-C", "Dolphin.Display.Fullscreen=True", "-e", f + "gc/Wind Isle (USA).iso"]); self.assertEqual(g["Halls"]["cmd"], [self.home + "/Games/Emulators/xenia/xenia_canary.exe", "--fullscreen=true", f + "xbox360/Halls.iso"])
            self.assertEqual(g["Night Drive"]["cmd"], [L + "/Programs/PCSX2/pcsx2-qt.exe", "-batch", "-fullscreen", "--", f + "ps2/Night Drive (USA).iso"]); self.assertIn("Star Knight", g); self.assertTrue(m.installed(m.PRIMEHACK)); self.assertEqual(m.DATA, L + "/All Games")
            with mock.patch.object(m, "running", return_value=False): self.assertIsNone(m.trouble(g["Wind Isle"])); self.assertIn("isn't installed", m.trouble(g["Canyon"])); self.assertIsNone(m.trouble(g["Halls"]))
            for running, ident, want in ((1000, "1000,0", True), (0, "1000,0", False), (5, "1000,0", False), (5, f"{3000000000 << 32 | 0x02000000},3000000000", True)):
                with mock.patch.object(m, "registry", return_value=running): self.assertEqual(m.still_on("steam", ident)(), want)
    def test_xinput(self):
        with mock.patch.object(subprocess, "run"): m = self.load("win32", {"LOCALAPPDATA": self.home + "/L"})
        seen = []; pad = m.XPad(seen.append); now = {"b": 0, "lt": 0, "x": 0, "y": 0}
        class Lib:
            def XInputGetState(self, n, b):
                if n: return 1167
                b.raw = struct.pack("<IHBBhhhh", 1, now["b"], now["lt"], 0, now["x"], now["y"], 0, 0); return 0
        pad.lib = Lib(); now["b"] = 0x1000; pad.poll(); self.assertEqual(seen, [])                      # held since before
        now["b"] = 0; pad.poll(); now["b"] = 0x1000; pad.poll(); pad.poll(); self.assertEqual(seen, ["play"]); now.update(b=0, lt=200); pad.poll(); pad.poll(); self.assertEqual(seen, ["play", "letter-"])
        now.update(lt=0, y=30000); pad.poll(); pad.poll(); self.assertEqual(seen[2:], ["up"]); now["y"] = 0; pad.poll(); self.assertIsNone(pad.held); now["b"] = 8; pad.poll(); self.assertEqual(seen[-1], "right"); now["b"] = 0; pad.poll()
    def test_time_and_sync(self):
        """Time played is added up, and Syncthing is found where each system keeps it and asked only on this computer."""
        for p, conf, docs in (("linux", "/.local/state/syncthing", None), ("darwin", "/Library/Application Support/Syncthing", self.home + "/Library/Application Support/Dolphin/GC"), ("win32", "/L/Syncthing", "C:\\Users\\me\\Documents\\Dolphin Emulator\\GC")):
            with mock.patch.object(subprocess, "run"): m = self.load(p, {"LOCALAPPDATA": self.home + "/L"})
            os.makedirs(m.DATA, exist_ok=True); lock = mock.MagicMock(LK_NBLCK=2)
            with mock.patch.dict(sys.modules, {"msvcrt": lock}): m.add_time("x", 60.4); m.add_time("x", 30); self.assertEqual(lock.locking.called, p == "win32")
            with open(m.DATA + "/time.json") as f: self.assertEqual(m.json.load(f), {"x": 90})
            s = m.Sync(); self.assertFalse(s.look()); put(self.home + conf + "/config.xml", "<gui enabled='true'><address>0.0.0.0:8384</address><apikey>k</apikey></gui>"); asked = []
            says = {"system/status": {"myID": "A"}, "config/devices": [{"deviceID": "B", "name": "Deck"}], "system/connections": {"connections": {"B": {"connected": True}}}, "config/folders": [{"id": "f", "path": docs or self.home + "/.var/app/org.DolphinEmu.dolphin-emu/data/dolphin-emu/GC", "devices": [{"deviceID": "A"}, {"deviceID": "B"}]}], "db/status?folder=f": {}, "db/completion?folder=f&device=B": {"needItems": 0, "needDeletes": 0}}
            def answer(q, timeout): asked.append(q.full_url); return m.json_file(says[q.full_url.split("/rest/")[1]])
            m.json_file = lambda x: __import__("io").StringIO(m.json.dumps(x))
            with mock.patch.object(m.urllib.request, "build_opener", return_value=mock.Mock(open=answer)): self.assertTrue(s.look())
            g = {"id": "rom:gc:x", "system": "gc", "app": "org.DolphinEmu.dolphin-emu", "emulator": "Dolphin"}; self.assertEqual(s.say(g), "Saves synced with Deck"); self.assertEqual(s.say({**g, "system": "ps2", "app": "net.pcsx2.PCSX2", "emulator": "PCSX2"}), "")
            self.assertTrue(asked and all(u.startswith("http://127.0.0.1:8384/rest/") for u in asked))
    def test_artwork_loads(self):
        for p in ("darwin", "win32"):
            with mock.patch.object(subprocess, "run"): m = self.load(p, {"LOCALAPPDATA": self.home + "/L"}, "game-artwork")
            self.assertEqual(m.DATA, m.L.DATA + "/artwork"); self.assertTrue(m.entries())
    def test_mac_start(self):
        """The Mac app's start script: with everything there, and with GTK missing."""
        r = self.home + "/x.app/Contents"; s = r + "/MacOS/start"; os.makedirs(r + "/Resources"); put(s, open(REPO + "/packaging/macos/start.sh").read().replace("PROGRAM", "game-launcher")); b = self.home + "/brew"; put(b + "/python3", '#!/bin/sh\n[ -e "$0.bad" ] && exit 1\n[ "$2" = -c ] || printf "%s|" "$@"\n'); put(self.home + "/bin/osascript", '#!/bin/sh\ncat >/dev/null; echo "Copy Command"\n'); put(self.home + "/bin/pbcopy", f'#!/bin/sh\ncat > "{self.home}/copied"\n')
        for f in (s, b + "/python3", self.home + "/bin/osascript", self.home + "/bin/pbcopy"): os.chmod(f, 0o755)
        run = lambda: subprocess.run(["sh", s, "--now"], env={"PATH": self.home + "/bin:/usr/bin:/bin", "ALL_GAMES_BREW": b}, capture_output=True, text=True, check=True).stdout
        self.assertEqual(run(), f"-I|-X|utf8|{r}/Resources/bin/game-launcher|--now|"); put(b + "/python3.bad"); self.assertEqual(run(), ""); self.assertIn("brew install gtk+3", open(self.home + "/copied").read())
if __name__ == "__main__": unittest.main(warnings="ignore")
