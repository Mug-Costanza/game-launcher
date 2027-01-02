#!/usr/bin/python3
"""Pretends to be Linux, a Mac and Windows, with made-up folders in a temporary home, and checks which games are found and how they would start. Starts nothing.
    /usr/bin/python3 tests/test_platforms.py"""
import importlib.machinery, importlib.util, json, os, plistlib, sqlite3, struct, subprocess, sys, tempfile, threading, unittest, urllib.request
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
        """The program as it would be on that system. Mac and Windows paths all have / here; Windows takes \\ for the same, so until the next one is loaded this does too."""
        mock.patch.stopall(); self.addCleanup(mock.patch.stopall)
        for n in ("exists", "lexists", "getmtime", "normpath") if platform == "win32" else (): mock.patch.object(os.path, n, lambda p, f=getattr(os.path, n): f(p.replace("\\", "/") if isinstance(p, str) else p)).start()
        with mock.patch.object(sys, "platform", platform), mock.patch.dict(os.environ, {"HOME": self.home, **dict(env)}):
            l = importlib.machinery.SourceFileLoader("fake", f"{REPO}/bin/{program}"); m = importlib.util.module_from_spec(importlib.util.spec_from_loader("fake", l)); l.exec_module(m); return m
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.home = t.name
        for s, n in ROMS.items(): put(f"{self.home}/Games/ROMs/{s}/{n}", b"x")
    def games(self, m): found = m.scan(); self.names = [g["name"] for g in found]; return {g["name"]: g for g in found}
    def test_linux(self):
        steam(self.home + "/.steam/steam", self.home + "/lib"); os.makedirs(self.home + "/.local/share/flatpak/app/org.DolphinEmu.dolphin-emu"); m = self.load("linux"); f = self.home + "/Games/ROMs/"
        with mock.patch.object(m, "USUAL_ROMS", [self.home + "/Games/ROMs"]): g = self.games(m)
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
        self.assertNotIn("Halls", g); self.assertIn("Star Knight", g); self.assertEqual(g["Roblox"]["cmd"], [A + "Roblox.app/Contents/MacOS/RobloxPlayer"])
        with mock.patch.object(m, "emulator_open", return_value=False): self.assertIsNone(m.trouble(g["Block Hero"])); self.assertIn("needs one more part", m.trouble(g["Star Knight"]))
        with mock.patch.object(m, "emulator_open", return_value=True): self.assertIn("already open", m.trouble(g["Wind Isle"]))
        ps = "  10    10 S    /bin/sh\n  11    11 S+   " + g["Star Miner"]["folder"] + "/Star.app/Contents/MacOS/star --x\n  12    77 S    dolphin\n  13    78 Z    (gone)\n"
        with mock.patch.object(m.subprocess, "run", return_value=mock.Mock(stdout=ps)):
            for want, kind, ident in ((True, "steam", g["Star Miner"]["folder"]), (False, "steam", self.home + "/lib/steamapps/common/Star"), (True, "own", "77"), (False, "own", "78")): self.assertEqual(m.still_on(kind, ident)(), want)
    def test_windows(self):
        L = self.home + "/AppData/Local"; P = self.home + "/PF"; P86 = self.home + "/PF86"; env = {"LOCALAPPDATA": L, "ProgramFiles": P, "ProgramFiles(x86)": P86, "SystemDrive": self.home + "/C", "APPDATA": self.home + "/AppData/Roaming"}
        steam(P86 + "/Steam", self.home + "/lib"); put(P + "/Dolphin-x64/Dolphin.exe"); put(P + "/Dolphin-x64/Qt6Core.dll"); put(self.home + "/C/RetroArch-Win64/retroarch.exe"); put(self.home + "/C/RetroArch-Win64/cores/mesen_libretro.dll"); put(self.home + "/Games/Emulators/xenia/xenia_canary.exe"); put(L + "/Programs/PCSX2/pcsx2-qt.exe"); put(self.home + "/Games/Emulators/PrimeHack/Dolphin.exe")
        put(L + "/All Games/rom-folders.txt", "\ufeff# mine\n\"" + self.home + "/more\"\n"); put(self.home + "/more/snes/Star Knight (USA).sfc"); put(self.home + "/more/n3ds/Kite Day (USA).3ds", b"x")
        with mock.patch.object(subprocess, "run"): m = self.load("win32", env)
        with mock.patch.dict(os.environ, env):
            g = self.games(m); f = self.home + "/Games/ROMs/"
            self.assertEqual(g["Star Miner"]["cmd"], [P86 + "/Steam/steam.exe", "steam://rungameid/1000"]); self.assertEqual(g["My Game"]["cmd"][1], f"steam://rungameid/{3000000000 << 32 | 0x02000000}")
            self.assertEqual(g["Wind Isle"]["cmd"], [P + "/Dolphin-x64/Dolphin.exe", "-b", "-C", "Dolphin.Display.Fullscreen=True", "-e", f + "gc/Wind Isle (USA).iso"]); self.assertEqual(g["Halls"]["cmd"], [self.home + "/Games/Emulators/xenia/xenia_canary.exe", "--fullscreen=true", f + "xbox360/Halls.iso"])
            self.assertEqual(g["Night Drive"]["cmd"], [L + "/Programs/PCSX2/pcsx2-qt.exe", "-batch", "-fullscreen", "--", f + "ps2/Night Drive (USA).iso"]); self.assertIn("Star Knight", g); self.assertTrue(m.installed(m.PRIMEHACK)); self.assertEqual(m.DATA, L + "/All Games")
            with mock.patch.object(m, "emulator_open", return_value=False): self.assertIsNone(m.trouble(g["Wind Isle"])); self.assertIn("Azahar isn't installed", m.trouble(g["Kite Day"])); self.assertIn("\"mupen64plus_next\"", m.trouble(g["Canyon"])); self.assertIsNone(m.trouble(g["Halls"]))      # without RMG, RetroArch plays the Nintendo 64
            os.remove(P + "/Dolphin-x64/Qt6Core.dll"); self.assertEqual(self.games(m)["Wind Isle"]["cmd"], [P + "/Dolphin-x64/Dolphin.exe", "-b", "-e", f + "gc/Wind Isle (USA).iso"])      # one from before 2017 has no Qt and knows no -C
            for running, ident, want in ((1000, "1000,0", True), (0, "1000,0", False), (5, "1000,0", False), (5, f"{3000000000 << 32 | 0x02000000},3000000000", True)):
                with mock.patch.object(m, "registry", return_value=running): self.assertEqual(m.still_on("steam", ident)(), want)
    def test_new_on_windows(self):
        """Launch options, folders of the emulators, updates and trailers, which differ there."""
        m = self.load("win32", {"LOCALAPPDATA": self.home + "/AppData/Local", "APPDATA": self.home + "/AppData/Roaming"}); put(self.home + "/Documents/Dolphin Emulator/Config/Dolphin.ini"); l = self.load("linux")
        self.assertEqual(m.split_words(r'-a "C:\\My Games\\x" -b'), ["-a", r"C:\\My Games\\x", "-b"]); self.assertFalse(m.Updates.ours()); self.assertEqual((m.SYSTEM, m.PACKAGE), ("", "")); self.assertTrue(m.CACHE.startswith(m.DATA)); self.assertTrue(l.CACHE.endswith("/.cache/game-launcher"))
        self.assertEqual(l.place(l.DOLPHIN, "config/dolphin-emu/GCPadNew.ini"), f"{self.home}/.var/app/{l.DOLPHIN}/config/dolphin-emu/GCPadNew.ini"); self.assertNotIn(".var", str(m.place(m.DOLPHIN, "config/dolphin-emu/GCPadNew.ini")))
    def item(self, top, name, **more):
        """One of Epic's notes about an installed game, with its folder."""
        d = f"{self.home}/Epic/{name}"; os.makedirs(d, exist_ok=True)
        put(f"{top}/EpicGamesLauncher/Data/Manifests/{name}.item", json.dumps({"AppName": name, "DisplayName": name + "™", "CatalogNamespace": "ns", "CatalogItemId": "it", "MainGameAppName": name, "AppCategories": ["public", "games", "applications"], "InstallLocation": d, **more}))
    def cave(self, path, exe, flavor):
        d = self.home + "/itch"; put(f"{d}/{exe}/x" if flavor == "app-macos" else f"{d}/{exe}"); os.makedirs(os.path.dirname(path)); db = sqlite3.connect(path)
        db.executescript("CREATE TABLE games (id, title, classification, cover_url, still_cover_url); CREATE TABLE caves (game_id, custom_install_folder, install_location_id, install_folder_name, verdict); CREATE TABLE install_locations (id, path);")
        ok = json.dumps({"candidates": [{"path": "index.html", "flavor": "html"}, {"path": exe, "flavor": flavor}]}); db.execute("INSERT INTO install_locations VALUES ('a', ?)", (self.home,))
        for i, name, kind, own, v in ((1, "Paper Boat", "game", "", ok), (2, "Level Maker", "tool", "", ok), (3, "Broken Boat", "game", "", "{"), (4, "Web Boat", "game", "", json.dumps({"candidates": [{"path": "index.html", "flavor": "html"}]}))): db.execute("INSERT INTO games (id, title, classification) VALUES (?, ?, ?)", (i, name, kind)); db.execute("INSERT INTO caves VALUES (?, ?, 'a', 'itch', ?)", (i, own, v))
        db.commit(); db.close()
    def heroic(self, top):
        """Heroic with one game that Epic's own program has too and one of its own."""
        for i in ("Orbit", "Solo"): os.makedirs(f"{self.home}/Heroic/{i}", exist_ok=True)
        put(top + "/legendaryConfig/legendary/installed.json", json.dumps({i: {"install_path": f"{self.home}/Heroic/{i}"} for i in ("Orbit", "Solo")}))
        put(top + "/store_cache/legendary_library.json", json.dumps({"library": [{"app_name": i, "title": i, "runner": "legendary"} for i in ("Orbit", "Solo")]})); put(top + "/store_cache/gog_library.json", "{")
    def quiet(self, m):
        """Broken files are reported; keep that out of the test's own output."""
        with mock.patch.object(sys, "stderr", __import__("io").StringIO()) as e: g = self.games(m); return g, e.getvalue()
    def test_windows_stores(self):
        """Other stores' games on Windows, from made-up files and registry entries, some of them broken."""
        h = self.home; P, P86, D, R, L = (f"{h}/{x}" for x in ("PF", "PF86", "Data", "Roaming", "L")); env = {"LOCALAPPDATA": L, "ProgramFiles": P, "ProgramFiles(x86)": P86, "ProgramData": D, "APPDATA": R}
        steam(P86 + "/Steam", h + "/lib"); self.item(D + "/Epic", "Orbit"); self.item(D + "/Epic", "Star Miner"); self.item(D + "/Epic", "UE_5.4", AppCategories=["public", "engines"]); self.item(D + "/Epic", "Orbit Skins", MainGameAppName="Orbit", AppCategories=["addons"]); self.item(D + "/Epic", "Brush Pack", AppCategories=["plugins", "plugins/engine"])
        self.item(D + "/Epic", "Half", bIsIncompleteInstall=True); self.item(D + "/Epic", "Editor", AppCategories=["public", "applications"]); self.item(D + "/Epic", "Gone", InstallLocation=h + "/nowhere"); self.item(D + "/Epic", "Moved", InstallLocation=h + "/nowhere", CatalogItemId=""); put(D + "/Epic/UnrealEngineLauncher/LauncherInstalled.dat", json.dumps({"InstallationList": [{"AppName": "Moved", "InstallLocation": h + "/Epic/Moved"}]}))
        for n, b in (("a", "{"), ("b", "[]"), ("c", "{}"), ("d", '{"AppName": 5}'), ("e", b"\xff\xfe\0")): put(f"{D}/Epic/EpicGamesLauncher/Data/Manifests/{n}.item", b)
        G = h + "/GOG"; put(G + "/Quest/bin/quest.exe"); put(G + "/Quest/goggame-11.info", json.dumps({"gameId": "11", "rootGameId": "11", "playTasks": [{"path": "setup.exe"}, {"isPrimary": True, "path": "bin\\quest.exe", "arguments": '-a "b c"', "workingDir": "bin"}]})); put(G + "/Old/old.exe"); put(G + "/Bad/bad.exe"); put(G + "/Bad/goggame-14.info", "{"); put(G + "/My Game/my.exe")
        A = P + "/EA Games/"; xml = lambda i, t, exe: f'<?xml version="1.0"?><DiPManifest><contentIDs><contentID>{i}</contentID><contentID>9</contentID></contentIDs><gameTitles><gameTitle locale="de_DE">Falsch</gameTitle><gameTitle locale="en_US">{t}</gameTitle></gameTitles><runtime><launcher><filePath>[HKEY_LOCAL_MACHINE\\X\\Install Dir]{exe}</filePath></launcher></runtime></DiPManifest>'
        put(A + "Goal/__Installer/installerdata.xml", xml(71, "Goal™ 26", "goal.exe")); put(A + "Goal/goal.exe"); put(A + "Coming/__Installer/installerdata.xml", xml(72, "Coming", "coming.exe")); put(A + "Torn/__Installer/installerdata.xml", "<DiP"); put(h + "/Else/Tank/__Installer/installerdata.xml", xml(73, "Tank", "tank.exe")); put(h + "/Else/Tank/tank.exe"); put(h + "/Classic/x.exe")
        put(D + "/Origin/LocalContent/Classic/c.mfst", "?id=OFB-EAST%3a5&dipinstallpath=&dipInstallPath=" + (h + "/Classic").replace("/", "%5c")); put(D + "/Origin/LocalContent/S/s.mfst", "?id=5%40steam&dipInstallPath=" + h + "/Else"); put(D + "/Origin/LocalContent/S/t.mfst", b"\xff\0")
        for x in ("Ubi/Isle", "Bnet/Hero", "Bnet/Star", "Amz/Farm"): os.makedirs(f"{h}/{x}")
        put(P86 + "/Battle.net/Battle.net.exe"); part = lambda n, b: bytes([n << 3 | 2, len(b)]) + b; put(D + "/Battle.net/Agent/product.db", part(1, part(1, b"s2_enus") + part(2, b"s2") + part(3, part(1, (h + "/Bnet/Star").encode()) + b"\x10\x01")) + part(1, b"\x0a\x50") + part(1, part(1, b"agent") + part(3, part(1, h.encode()))))
        os.makedirs(L + "/Amazon Games/Data/Games/Sql"); db = sqlite3.connect(L + "/Amazon Games/Data/Games/Sql/GameInstallInfo.sqlite"); db.execute("CREATE TABLE DbSet (Id, ProductTitle, InstallDirectory, Installed)")
        for r in (("amzn1.x", "Farm", h + "/Amz/Farm", 1), ("amzn1.y", "Not now", h, 0), ("amzn1.z", None, None, 1)): db.execute("INSERT INTO DbSet VALUES (?, ?, ?, ?)", r)
        db.commit(); db.close(); self.cave(R + "/itch/db/butler.db", "boat.exe", "windows"); self.heroic(R + "/heroic")
        keys = {r"Software\GOG.com\Games": [("11", {"gameid": "11", "gamename": "Quest", "path": G + "/Quest"}), ("12", {"gameid": "12", "gamename": "Quest Extra", "path": G + "/Quest", "dependson": "11"}), ("13", {"gamename": "Old", "path": G + "/Old", "exe": G + "/Old/old.exe", "launchparam": "-x"}), ("14", {"gamename": "Bad", "path": G + "/Bad"}), ("15", {}), ("16", {"gamename": "My Game", "path": G + "/My Game", "exe": G + "/My Game/my.exe"})],
            r"Software\Ubisoft\Launcher\Installs": [("635", {"installdir": h + "/Ubi/Isle/"}), ("636", {"installdir": h + "/lib/steamapps/common/Star Miner/"}), ("x", {"installdir": h + "/Ubi"}), ("637", {})],
            r"Software\Microsoft\Windows\CurrentVersion\Uninstall": [("Uplay Install 635", {"displayname": "Isle Raider®"}), ("{1}", {"installlocation": h + "/Else/Tank\\"}), ("Hearthstone", {"installlocation": h + "/Bnet/Hero", "uninstallstring": '"C:\\ProgramData\\Battle.net\\Agent\\Blizzard Uninstaller.exe" --lang=enUS --uid=hs_beta --displayname="Hearthstone"'}), ("T", {"installlocation": h, "uninstallstring": "Battle.net --uid=prometheus_test "}), ("odd", {"installlocation": 5})]}
        with mock.patch.object(subprocess, "run"): m = self.load("win32", env)
        with mock.patch.dict(os.environ, env), mock.patch.object(m, "registry_keys", lambda k, only=(): [(n, {x: v[x] for x in only if x in v} if only else v) for n, v in keys.get(k, [])]), mock.patch.object(m, "opens", return_value=True):
            every, said = self.quiet(m); g = {n: x for n, x in every.items() if x["group"] in m.STORES.values()}
            self.assertEqual({n: x["group"] for n, x in g.items()}, {"Orbit": "Epic Games", "Moved": "Epic Games", "Solo": "Epic Games", "Quest": "GOG", "Old": "GOG", "My Game": "GOG", "Goal 26": "EA", "Tank": "EA", "Classic": "EA", "Isle Raider": "Ubisoft", "Hearthstone": "Battle.net", "StarCraft II": "Battle.net", "Farm": "Amazon Games", "Paper Boat": "itch.io"})
            self.assertEqual({n: x["cmd"] for n, x in g.items()}, {"Orbit": ["open", "com.epicgames.launcher://apps/ns%3Ait%3AOrbit?action=launch&silent=true"], "Moved": ["open", "com.epicgames.launcher://apps/Moved?action=launch&silent=true"], "Solo": ["open", "heroic://launch/legendary/Solo?gui=false"],
                "Quest": ["open", G + "/Quest/bin/quest.exe", '-a "b c"', G + "/Quest/bin"], "Old": ["open", G + "/Old/old.exe", "-x", G + "/Old"], "My Game": ["open", G + "/My Game/my.exe", "", G + "/My Game"], "Goal 26": ["open", "origin2://game/launch?offerIds=71,9&autoDownload=1"], "Tank": ["open", "origin2://game/launch?offerIds=73,9&autoDownload=1"], "Classic": ["open", "origin2://game/launch?offerIds=OFB-EAST:5&autoDownload=1"],
                "Isle Raider": ["open", "uplay://launch/635/0"], "Hearthstone": [P86 + "/Battle.net/Battle.net.exe", "--exec=launch WTCG"], "StarCraft II": [P86 + "/Battle.net/Battle.net.exe", "--exec=launch S2"], "Farm": ["open", "amazon-games://play/amzn1.x"], "Paper Boat": ["open", h + "/itch/boat.exe", "", h + "/itch"]})
            self.assertEqual(every["Star Miner"]["group"], "Steam"); self.assertEqual(sorted(self.names).count("My Game") + sorted(self.names).count("Orbit") + sorted(self.names).count("Star Miner"), 3); self.assertIn("epic_games", said); self.assertIn("gog_games", said)
            self.assertIsNone(m.trouble(g["Quest"])); self.assertIn("isn't installed", m.trouble({**g["Quest"], "folder": h + "/nowhere"}))
            there = [(4, G + "/Quest\\bin\\quest.exe")]; k = mock.Mock(**{"OpenProcess.return_value": 9, "WaitForSingleObject.return_value": 0x102})      # Windows' own functions: it lets us wait for the program, which is still running
            with mock.patch.object(m, "open_programs", lambda: there), mock.patch.object(m.ctypes, "WinDLL", return_value=k, create=True):
                on = m.still_on("folder", G + "/Quest"); self.assertTrue(on()); self.assertTrue(on()); k.OpenProcess.assert_called_once_with(0x100000, 0, 4); self.assertFalse(m.still_on("folder", G + "/Que")())
                there.clear(); k.WaitForSingleObject.return_value = 0; self.assertFalse(on()); k.CloseHandle.assert_called_once_with(9)      # closed
        with mock.patch.dict(os.environ, env), mock.patch.object(m, "registry_keys", lambda k, only=(): []), mock.patch.object(m, "opens", return_value=False): self.assertEqual({x["group"] for x in self.quiet(m)[0].values()} & set(m.STORES.values()), {"Battle.net", "itch.io"})      # those two don't go by addresses
    def test_own(self):
        """Games added by hand: what can be chosen on each system and how it starts. One entry is broken."""
        h = self.home; f = h + "/Things/"; put(f + "Rock Run/RockRun-win64.exe"); put(f + "a.lnk"); put(f + "setup.msi"); put(f + "go.sh", "#!/bin/sh\n"); put(f + "elf", b"\x7fELF"); put(f + "mach", b"\xcf\xfa\xed\xfe"); app(f + "Rock.app", "rock"); rom = h + "/Games/ROMs/nes/Block Hero (USA).nes"
        for p, yes, start, folder in (("linux", ("go.sh", "elf"), None, None), ("darwin", ("Rock.app", "go.sh", "mach"), ["open", f + "Rock.app", "--args", "-x", "a b"], f + "Rock.app"), ("win32", ("Rock Run/RockRun-win64.exe", "a.lnk", "setup.msi"), ["open", f + "Rock Run/RockRun-win64.exe", '-x "a b"', f + "Rock Run"], None)):
            with mock.patch.object(subprocess, "run"): m = self.load(p, {"LOCALAPPDATA": h + "/L", "ProgramData": h + "/PD", "APPDATA": h + "/R"})
            self.assertEqual({x for x in ("Rock Run/RockRun-win64.exe", "a.lnk", "setup.msi", "go.sh", "elf", "mach", "Rock.app") if m.is_program(f + x)}, set(yes)); self.assertEqual(m.guess(f + "Rock Run/RockRun-win64.exe"), "Rock Run"); self.assertEqual(m.systems_for(rom)[0], "nes"); self.assertEqual(m.DROPS, p != "darwin")
            m.keep_own({"1": {"name": "Mine", "how": "program", "file": f + yes[0], "options": '-x "a b"'}, "2": {"name": "Rom", "how": "rom", "system": "nes", "file": rom}, "3": {"name": "Bad", "how": "program", "file": 5}, "4": 7})
            with mock.patch.object(sys, "stderr", __import__("io").StringIO()): g = {x["name"]: x for x in m.own_games()}
            self.assertEqual(set(g), {"Mine", "Rom"}); self.assertEqual(g["Mine"]["cmd"], start or [f + "go.sh", "-x", "a b"]); self.assertEqual(g["Mine"].get("folder"), folder); self.assertEqual(g["Rom"]["group"], "NES")
            if p == "linux": self.assertEqual(m.windows_command("5", ["/x/y.exe"]), ["/usr/bin/env", f"WINEPREFIX={m.DATA}/windows/5", "wine", "/x/y.exe"]); continue
            app(h + "/Applications/Zed.app", "z"); S = "/Microsoft/Windows/Start Menu/Programs/"; put(h + "/PD" + S + "Zed/Zed.lnk"); put(h + "/PD" + S + "Zed/Uninstall Zed.lnk"); put(h + "/R" + S + "Bee.lnk")
            with mock.patch.dict(os.environ, {"ProgramData": h + "/PD", "APPDATA": h + "/R"}): n = m.programs_here()
            self.assertEqual([x for x, _ in n if x in ("Zed", "Bee") or "nstall" in x], ["Zed"] if p == "darwin" else ["Bee", "Zed"])
    def test_mac_stores(self):
        S = self.home + "/Library/Application Support"; A = self.home + "/Applications/"; steam(S + "/Steam", self.home + "/lib"); app(A + "Epic Games Launcher.app", "Epic"); app(A + "Heroic.app", "Heroic"); self.item(S + "/Epic", "Orbit"); put(S + "/Epic/EpicGamesLauncher/Data/Manifests/x.item", "{"); self.heroic(S + "/heroic"); self.cave(S + "/itch/db/butler.db", "Boat.app", "app-macos")
        app(A + "Quest.app", "quest"); put(A + "Quest.app/Contents/Resources/goggame-11.info", json.dumps({"gameId": "11", "rootGameId": "11", "name": "Quest"})); put(A + "Quest.app/Contents/Resources/goggame-12.info", json.dumps({"gameId": "12", "rootGameId": "11", "name": "Quest Extra"})); m = self.load("darwin"); g = {n: x for n, x in self.quiet(m)[0].items() if x["group"] in m.STORES.values()}
        self.assertEqual({n: (x["group"], x["cmd"], x["folder"]) for n, x in g.items()}, {"Orbit": ("Epic Games", ["open", "com.epicgames.launcher://apps/ns%3Ait%3AOrbit?action=launch&silent=true"], self.home + "/Epic/Orbit"), "Solo": ("Epic Games", ["open", "heroic://launch/legendary/Solo?gui=false"], self.home + "/Heroic/Solo"),
            "Quest": ("GOG", ["open", A + "Quest.app"], A + "Quest.app"), "Paper Boat": ("itch.io", ["open", self.home + "/itch/Boat.app"], self.home + "/itch")})
        with mock.patch.object(m.subprocess, "run", return_value=mock.Mock(stdout=f"  11    11 S+   {A}Quest.app/Contents/MacOS/quest\n")): self.assertTrue(m.still_on("started", g["Quest"]["folder"])()); self.assertFalse(m.still_on("folder", g["Orbit"]["folder"])())
    def test_rom_folders(self):
        for platform, extra in (("darwin", 0), ("win32", 0), ("win32", 1)):
            with self.subTest(platform=platform, extra=extra), tempfile.TemporaryDirectory() as h:
                m = self.load(platform, {"HOME": h, "LOCALAPPDATA": h + "/data", **({"ALL_GAMES_ROMS": h + "/away"} if extra else {})}); top = h + "/Games/ROMs"
                self.assertEqual(m.rom_folder(), top); os.makedirs(top + "/mame"); put(top + "/nes/Mine.nes", b"x"); new = m.rom_folders()      # a folder that isn't connected is never made
                self.assertNotIn("nes", new); self.assertNotIn("arcade", new); self.assertIn("ps2", new); self.assertEqual("xbox360" in new, platform == "win32"); self.assertFalse(os.path.exists(h + "/away"))
                self.assertIn("PlayStation 2", open(top + "/Which folder is which.txt").read()); self.assertEqual(m.rom_folders(), [])
                asked = []; a = mock.Mock(group="NES"); a.group = m.SYSTEMS["nes"][0]
                with mock.patch.object(m, "spawn", asked.append): m.Launcher.open_roms(a)
                self.assertEqual(asked, [["open", os.path.normpath(top + "/nes")]])
    def lacks(self, m, g):
        """What a game lacks on a PC with an Intel or AMD processor, and on one with ARM, for which RetroArch's site has no parts."""
        with mock.patch("platform.machine", return_value="AMD64"): a = m.lacking(g)
        with mock.patch("platform.machine", return_value="ARM64"): return a, m.lacking(g)
    def test_first_start(self):
        """ROMs that are somewhere already, Steam, and an emulator that is missing, on Windows; and settings that only Linux has."""
        h = self.home; e = {"LOCALAPPDATA": h + "/L", "ProgramFiles": h + "/PF", "ProgramFiles(x86)": h + "/PF86", "SystemDrive": h + "/C"}
        with mock.patch.object(subprocess, "run"): m = self.load("win32", e)
        put(h + "/D/ROMs/snes/Star Knight (USA).sfc"); put(h + "/E/Games/ROMs/nes/A.nes"); put(h + "/E/Games/ROMs/nes/B.nes"); put(h + "/Games/ROMs/ps1/Orbit/Orbit.cue"); put(h + "/Games/ROMs/ps1/Orbit/Orbit.bin")
        with mock.patch.dict(os.environ, e), mock.patch.object(m, "drives", lambda: [h + "/D", h + "/E"]), mock.patch.object(m, "spawn") as s:
            self.assertEqual(m.old_roms(), [(2, h + "/E/Games/ROMs"), (1, h + "/D/ROMs")]); self.assertFalse(m.unasked()); g = self.games(m); self.assertEqual(g["Orbit"]["file"], h + "/Games/ROMs/ps1/Orbit/Orbit.cue")
            self.assertFalse(m.has_steam()); put(h + "/PF86/Steam/steam.exe"); self.assertTrue(m.has_steam()); m.open_steam(); s.assert_called_with([h + "/PF86/Steam/steam.exe"])
            self.assertEqual(m.lacking(g["Halls"]), ("Xenia", [])); self.assertEqual(self.lacks(m, g["Block Hero"]), (("RetroArch", ["mesen", "nestopia", "fceumm"]), ("RetroArch", []))); put(h + "/Games/Emulators/xenia/xenia_canary.exe"); self.assertIsNone(m.lacking(g["Halls"]))      # installed meanwhile
            put(h + "/C/RetroArch-Win64/retroarch.exe"); self.assertEqual(self.lacks(m, g["Block Hero"]), (("", ["mesen", "nestopia", "fceumm"]), None)); self.assertIn("Online Updater", m.trouble(g["Block Hero"])); put(h + "/C/RetroArch-Win64/cores/nestopia_libretro.dll"); self.assertEqual(self.lacks(m, g["Block Hero"]), (None, None))
            with mock.patch.object(m, "emulator_open", return_value=False): self.assertIsNone(m.trouble(g["Block Hero"]))
            self.assertTrue(all(x[2] in m.SITES for x in m.SYSTEMS.values())); m.keep_roms(h + "/D/ROMs"); self.assertEqual(m.rom_folder(), h + "/D/ROMs"); self.assertTrue(m.store("menu-x", 1)[0].startswith(m.DATA)); self.assertEqual(m.brief("D:/ROMs/nes"), "D:\\ROMs\\nes")
        with mock.patch.object(sys, "platform", "win32"), mock.patch.object(m.os.path, "isdir", lambda d: d in ("C:/", "D:/")): self.assertEqual(m.drives(), ["C:", "D:"])
    def test_names(self):
        """What a file's name says besides the title is left out, a game keeps the number it had, and two different translations stay apart."""
        m = self.load("linux")
        for n, want in (("Mother 3 (English translation).gba", "Mother 3"), ("Mother 3 (Japan) [T-En by Tomato v1.3].gba", "Mother 3"), ("Policenauts (Disc 1) (English translation).cue", "Policenauts"), ("0043 - Advance Wars (USA).gba", "Advance Wars"), ("Star Fox 64.z64", "Star Fox 64"), ("Legend of Zelda, The - A Link to the Past (USA).sfc", "The Legend of Zelda: A Link to the Past")): self.assertEqual(m.nice(n), want, n)
        self.assertEqual(m.sought("Mother 3 (English translation)"), "Mother 3"); f = self.home + "/Games/ROMs/"
        for n in ("gba/Moon Base (Japan).gba", "gba/Moon Base (Japan) (English translation).gba", "gba/Sea Quest (English translation).gba", "gba/Sea Quest (French translation).gba"): put(f + n, b"x")
        with mock.patch.object(m, "USUAL_ROMS", [self.home + "/Games/ROMs"]): g = [x for x in self.games(m).values() if x.get("system") == "gba"]
        self.assertEqual([x["file"] for x in g if x["name"] == "Moon Base"], [f + "gba/Moon Base (Japan) (English translation).gba"]); self.assertEqual(len([x for x in g if x["name"].startswith("Sea Quest")]), 2); self.assertEqual(len({x["id"] for x in g}), 3)
    def test_looking_for_updates(self):
        """GitHub is asked again after an hour, not before, and not at all if that is switched off, unless the user presses the button."""
        m = self.load("linux")
        for past, on, now, want in ((3500, True, False, False), (3700, True, False, True), (3700, False, False, False), (10, False, True, True), (-9000, True, False, True)):      # the last: the computer's clock was set back
            a = mock.Mock(looking=False, updating="", first=False, updates=on, asked=m.time.time() - past)
            with mock.patch.object(m.threading, "Thread") as t: m.Updates.check_updates(a, now)
            self.assertEqual(t.called, want, (past, on, now))
    def test_boxes(self):
        """A box is found although the collection writes the name another way, but never one with another number or of another game."""
        a = self.load("linux", program="game-artwork"); there = ["Pokemon - Crystal Version (USA, Europe)", "Pokemon - FireRed Version (USA, Europe)", "Mother 3 (Japan)", "Mega Man 2 (USA)", "Mega Man (USA)"]
        with mock.patch.object(a, "boxes", lambda s, more=False: [(n, n.casefold()) for n in there]):
            for n, want in (("Pokemon Crystal (USA).gba", there[0]), ("Pokemon Fire Red.gba", there[1]), ("Mother 3 (English translation).gba", there[2]), ("Megaman 2.gba", there[3]), ("Mega Man 3.gba", None), ("Crystal.gba", None)): self.assertEqual([x["title"] for x in a.libretro({"system": "gba", "name": a.L.nice(n), "file": n})], [want] if want else [], n)
    def test_whole_titles(self):
        """A game that only lies in a folder has its whole title, not the short one of its program, and the store it was downloaded from; favorites and play time stay with it."""
        pe = b"MZ" + bytes(58) + struct.pack("<I", 64) + b"PE\0\0" + bytes(200); D = self.home + "/Win/Users/Me/Downloads"
        put(D + "/Funkin/Funkin.exe", pe); put(D + "/Funkin/assets/a.png"); put(D + "/Funkin/lime.ndll"); put(D + "/stuff/SPOOKY/SPOOKY.exe", pe); put(D + "/stuff/SPOOKY/data.win"); put(D + "/SSF2BetaWindows/SSF2.exe", pe); put(D + "/SSF2BetaWindows/SSF2.swf"); put(D + "/SSF2BetaWindows/Adobe AIR/x")
        put(D + "/Super Long Cave Run v1.2.0/SLCR.exe", pe); put(D + "/Super Long Cave Run v1.2.0/data.win"); put(D + "/Celeste modded/Celeste.exe", pe); put(D + "/Celeste modded/data.win"); put(D + "/night-of-the-owl-windows/NightOfTheOwl.exe", pe); put(D + "/night-of-the-owl-windows/NightOfTheOwl_Data/app.info", b"Ann\nNight of the Owl: Dusk\n"); put(D + "/night-of-the-owl-windows.zip", b"PK")
        m = self.load("linux"); notes = {D + "/night-of-the-owl-windows.zip": "[ZoneTransfer]\nZoneId=3\nReferrerUrl=https://ann.itch.io/owl\nHostUrl=https://x.example/y", D + "/Super Long Cave Run v1.2.0/SLCR.exe": "ReferrerUrl=https://gamejolt.com/"}
        with mock.patch.object(m, "searched_places", lambda: [self.home + "/Win"]), mock.patch.object(m, "USUAL_ROMS", [self.home + "/Games/ROMs"]), mock.patch.object(m, "noted", lambda f: notes.get(f, "")):
            m.every_drive.mine = True; m.every_drive.busy = True; b = m.comb(self.home + "/Win", lambda both: None); m.every_drive.found = {self.home + "/Win": {"games": b[0], "pcs": b[1], "free": [], "at": 1}}; m.keep_page("pc:celeste", "https://eve.itch.io/celeste"); g = {x["name"]: x for x in m.pc_folder_games()}
        self.assertEqual({n: (x["id"], x["group"], x.get("page")) for n, x in g.items()}, {"Friday Night Funkin'": ("pc:funkin", "itch.io", "https://ninja-muffin24.itch.io/funkin"), "Spooky's House of Jump Scares": ("pc:spooky", "Game Jolt", "https://gamejolt.com/games/spooky-s-jump-scare-mansion/36962"), "Super Smash Flash 2": ("pc:ssf2", "PC", None),
            "Super Long Cave Run": ("pc:slcr", "Game Jolt", None), "Celeste": ("pc:celeste", "itch.io", "https://eve.itch.io/celeste"), "Night of the Owl: Dusk": ("pc:nightoftheowl", "itch.io", "https://ann.itch.io/owl")})
        self.assertEqual(g["Spooky's House of Jump Scares"]["on_steam"], 356670); self.assertEqual(m.page_of(g["Friday Night Funkin'"]), ("itch.io", ["xdg-open", "https://ninja-muffin24.itch.io/funkin"])); self.assertEqual([m.long_for(*x) for x in (("SSF2", "Super Smash Flash 2"), ("Ark", "Dark Souls"), ("Spooky", "Spooky's House"), ("SSF2", "Super Smash Flash"))], [True, False, True, False])
        self.assertEqual([m.true_title(*x)[0] for x in (("Ham", "/a/Hamlet stuff/Ham.exe", "/a/Hamlet stuff/Ham.exe"), ("Funkin", "/a/funkin-windows-64bit.zip", ""), ("Owl", "/a/Owl Race/win64/Owl.exe", "/a/Owl Race/win64/"), ("SSF2", "/a/ssf/SSF2.exe", "/a/ssf/"))], ["Ham", "Friday Night Funkin'", "Owl Race", "Super Smash Flash 2"])
    def test_same_name(self):
        """A game in a folder that shares its name with somebody else's on Steam: it isn't given that one's cover and trailer, and loses them if it has them. A cover that was chosen stays."""
        D = self.home + "/Games/"; put(D + "Rerun/Rerun.exe"); put(D + "Rerun/Rerun_Data/app.info", b"Dani\nRERUN\n"); put(D + "Other/Rerun.exe"); put(D + "Other/Rerun_Data/app.info", b"Ann\nRerun\n"); a = self.load("linux", program="game-artwork"); L = a.L; by = lambda n, *who: {"basic_info": {"developers": [{"name": w} for w in who]}, "reviews": {"summary_filtered": {"review_count": n}}}
        self.assertEqual([L.true_title("Rerun", D + d + "/Rerun.exe", D + d + "/") for d in ("Rerun", "Other")], [("RE:RUN", "https://danidev.itch.io/rerun", 0), ("Rerun", "", 0)])
        self.assertEqual([L.stranger(*x) for x in (("Dani", by(7, "pinnyo")), ("DefaultCompany", by(7, "pinnyo")), ("", by(7, "pinnyo")), ("Dani", by(9, "Dani Dev")), ("DefaultCompany", by(90000, "Maddy Makes Games")), ("Ann", {}))], [True, True, False, False, False, True])
        from gi.repository import GdkPixbuf
        def drawn(color, w=600, h=900): p = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, w, h); p.fill(color); return bytes(p.save_to_bufferv("png", [], [])[1])
        pics = {"theirs": drawn(0x2040c0ff), "mine": drawn(0xc02020ff)}; steam = lambda e: [{"p": "theirs", "_hero": None}]; shop = lambda u, *_: json.dumps({"items": [{"type": "app", "id": 5, "name": "Rerun"}]}).encode(); e = {"id": "pc:rerun", "name": "RE:RUN", "short": "Rerun", "page": "https://danidev.itch.io/rerun", "maker": "Dani"}; f = L.own_file("pc:rerun")
        with mock.patch.multiple(a, steam_store=steam, fetch=shop, get_picture=pics.get, store_item=lambda i: by(7, "pinnyo")):
            self.assertEqual(a.mistaken(e), []); put(f, drawn(0x2040c0ff, 300, 450)); self.assertEqual(a.mistaken(e), [f]); self.assertEqual(a.mistaken({**e, "maker": "", "page": None}), []); put(f, pics["mine"]); self.assertEqual(a.mistaken(e), [])
        with mock.patch.object(a, "store_item", lambda i: by(7, "Dani")), mock.patch.multiple(a, steam_store=steam, fetch=shop, get_picture=pics.get): put(f, pics["theirs"]); self.assertEqual(a.mistaken(e), [])
    def test_packed(self):
        """Console games in a .7z or .zip that their emulator can't open in there: listed like any other, unpacked into their console's folder the first time they are played, and the same game afterwards."""
        import shutil, zipfile
        m = self.load("linux"); R = self.home + "/Games/ROMs"; W = R + "/wii"; D = self.home + "/Downloads"; iso = lambda n: n + bytes(0x18 - len(n)) + b"\x5d\x1c\x9e\xa3" + bytes(3 << 20)
        def pack(f, **l):
            os.makedirs(os.path.dirname(f), exist_ok=True)
            with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z: [z.writestr(n.replace("__", "/"), b) for n, b in l.items()]
        os.makedirs(D); shutil.copy(REPO + "/tests/packed.7z", D + "/Jungle Return (USA) (En,Fr).7z"); pack(W + "/Moon Base/mb-usa.zip", **{"mb.wbfs": bytes(5000), "..__..__out.txt": b"x"}); pack(D + "/Holiday.zip", **{"beach.jpg": b"x", "film.iso": bytes(2 << 20)}); pack(D + "/Tool.zip", **{"a.iso": iso(b"A"), "b.exe": bytes(9 << 20)})
        pack(D + "/Two Parts (Disc 1).zip", **{"d__one.iso": iso(b"1")}); pack(D + "/Two Parts (Disc 2).zip", **{"d__two.iso": iso(b"2")}); put(D + "/broken.7z", b"7z"); pack(R + "/snes/Old Hero.zip", **{"Old Hero.sfc": bytes(1 << 15)})
        places = mock.patch.object(m, "USUAL_ROMS", [R, R]); places.start(); g = self.games(m); new = {"Jungle Return", "Moon Base", "Two Parts"}; self.assertEqual({n for n, x in g.items() if x.get("packed")}, new); self.assertEqual({g[n]["group"] for n in new}, {"Wii"}); self.assertEqual(len(g["Two Parts"]["packed"]), 2); self.assertNotIn("packed", g["Old Hero"])
        for n in new: seen = []; out = [m.unpack_rom("wii", *x, seen.append) for x in g[n]["packed"]]; self.assertTrue(seen and all(map(os.path.isfile, out)), n); self.assertEqual(out, [m.unpack_rom("wii", *x) for x in g[n]["packed"]])
        self.assertEqual(sorted(os.listdir(W)), ["Jungle Return (USA) (En,Fr)", "Moon Base", "Moon Base (unpacked)", "Two Parts (Disc 1)", "Two Parts (Disc 2)"]); self.assertFalse(os.path.exists(self.home + "/Games/out.txt") or os.path.exists(R + "/out.txt") or os.path.exists(m.UNPACKING))
        for gone in (False, True):                                            # the packed ones can be thrown away afterwards
            gone and [os.remove(f) for n in new for _, f in g[n]["packed"]]; h = self.games(m); self.assertEqual({n: h[n]["id"] for n in new}, {n: g[n]["id"] for n in new}); self.assertFalse([n for n, x in h.items() if x.get("packed")]); self.assertTrue(h["Jungle Return"]["cmd"][-1].endswith("/wii/Jungle Return (USA) (En,Fr)/Jungle Return (USA).iso"))
        shutil.copy(REPO + "/tests/packed.7z", D + "/Next.7z"); x = ("wii", "Next", D + "/Next.7z"); os.makedirs(W + "/.Old.unpacking"); put(m.UNPACKING, W + "/.Old.unpacking"); none = mock.Mock(free=1 << 20)
        with mock.patch.object(m.shutil, "disk_usage", return_value=none), self.assertRaisesRegex(OSError, "enough room to unpack Next. It takes 3 MB"): m.unpack_rom(*x)
        def stop(_): raise OSError(28, "No space left on device")
        with self.assertRaisesRegex(OSError, "No space"): m.unpack_rom(*x, stop)
        self.assertEqual([n for n in os.listdir(W) if n.startswith(".") or "Next" in n], [])
        # only the start of a disc is read to see what it is, and nothing after it is gone to: that would unpack all of it
        told = ["wii", 3145748, "Jungle Return/", "Jungle Return/Jungle Return (USA).iso"]; way = []; real = m.in_pack
        def watched(f):
            for n, size, take in real(f): way.append(n); yield n, size, lambda k, take=take: (way.append(k), take(k))[1]
        for end in (".7z", ".rar"):
            way.clear()
            with mock.patch.object(m, "in_pack", watched): self.assertEqual(json.loads(m.pack_look(REPO + "/tests/packed" + end)), told)
            self.assertTrue(way and isinstance(way[-1], int) and sum(x for x in way if isinstance(x, int)) < 1 << 20, way)
        self.assertEqual(m.rar_list(REPO + "/tests/packed.rar") and sorted(m.rar_list(REPO + "/tests/packed.rar")), [("Jungle Return/Jungle Return (USA).iso", 3 << 20), ("Jungle Return/readme.txt", 20)])
        # the list of games in the window never waits for a packed file: its game comes as soon as that was looked into
        m.ZIPS.clear(); m.ZIPS[None] = False; go, come = threading.Event(), threading.Event(); look = m.pack_look; m.UNPACKED_NEWS.append(come.set)
        with mock.patch.object(m.pack_in, "later", True), mock.patch.object(m, "pack_look", lambda f: (go.wait(20), look(f))[1]):
            self.assertNotIn("Next", self.games(m)); self.assertFalse(come.is_set()); go.set(); self.assertTrue(come.wait(20)); self.assertIn("packed", self.games(m)["Next"])
        places.stop()
    def test_trailers(self):
        """Trailers that come in pieces: what the lists say, the time that each piece gets, the first seconds kept ready on the disk; and that nobody forgets to ask for them."""
        import time; m = self.load("linux"); got = []; net = {}; box = lambda k, b: struct.pack(">I4s", len(b) + 8, k) + b
        def pull(u, most=0, headers={}, *_):
            got.append((u, headers.get("Range")))
            if u not in net: raise OSError("no connection")
            b = net[u]; r = headers.get("Range"); return (b[int(r[6:].split("-")[0]):int(r.split("-")[1]) + 1] if r else b), {}
        m.pull = pull; top = m.TRAILERS + "7/1/"; uri = top + "hls_264_master.m3u8"; self.addCleanup(m.HASTE.clear)
        head = lambda v, n: box(b"ftyp", b"iso6") + box(b"moov", box(b"mvhd", bytes(100)) + box(b"trak", box(b"mdia", box(b"mdhd", bytes([v, 0, 0, 0]) + bytes(16 if v else 8) + struct.pack(">I", n) + bytes(8)))))
        part = lambda at, v=1, flags=0x20000: box(b"styp", b"msdh") + box(b"sidx", bytes(44)) + box(b"moof", box(b"mfhd", bytes(8)) + box(b"traf", box(b"tfhd", struct.pack(">II", flags, 1)) + box(b"tfdt", struct.pack(">IQ" if v else ">II", v << 24, at)))) + box(b"mdat", b"picture")
        # the time in a piece
        time_of = lambda b: [struct.unpack_from(">Q" if b[i3] else ">I", b, i3 + 4)[0] for k, _, i, e in m.boxes(b) if k == b"moof" for k2, _, i2, e2 in m.boxes(b, i, e) if k2 == b"traf" for k3, _, i3, _ in m.boxes(b, i2, e2) if k3 == b"tfdt"]
        self.assertEqual((m.ticks(head(0, 12800)), m.ticks(head(1, 48000))), (12800, 48000)); self.assertRaises(ValueError, m.ticks, box(b"ftyp", b"iso6"))
        for v in (0, 1): b = m.moved(part(90000, v), -60000); self.assertEqual(time_of(b), [30000]); self.assertEqual([k for k, *_ in m.boxes(b)], [b"moof", b"mdat"]); self.assertEqual(time_of(m.moved(part(5, v), -60000)), [0])
        self.assertRaises(ValueError, m.moved, part(0, flags=1), 5); self.assertRaises(ValueError, lambda: list(m.boxes(part(0)[:-3])))
        # the lists: the best of no more than 720 lines, its sound, and nothing from elsewhere
        sound = '#EXT-X-MEDIA:TYPE=AUDIO,GROUP-ID="a",URI="ears.m3u8"\n'; way = lambda n, u: f'#EXT-X-STREAM-INF:AVERAGE-BANDWIDTH=1,BANDWIDTH={n},AUDIO="a"\n{u}\n'
        net[uri] = ("#EXTM3U\n" + sound + way(5800000, "big.m3u8") + way(2600000, "film.m3u8") + way(1000000, "low.m3u8")).encode(); self.assertEqual(m.film_ways(uri), [top + "film.m3u8", top + "ears.m3u8"]); self.assertEqual(m.film_ways(uri, 1500000)[0], top + "low.m3u8")
        rows = lambda s, n=10: "#EXTM3U\n" + f'#EXT-X-MAP:URI="d/init{s}.m4s"\n' + "".join(f"#EXTINF:3.0,\nd/{s}-{k}.m4s\n" for k in range(n)) + "#EXT-X-ENDLIST\n"; net[top + "film.m3u8"] = rows("v").encode(); net[top + "ears.m3u8"] = rows("s").encode()
        for s, n in (("v", 12800), ("s", 48000)): net[f"{top}d/init{s}.m4s"] = head(0, n); net.update({f"{top}d/{s}-{k}.m4s": part(3 * k * n) for k in range(10)})
        plan = m.film_plan(uri); self.assertEqual(plan["at"], [3. * k for k in range(11)]); self.assertEqual([h for h, _ in plan["sides"]], [top + "d/initv.m4s", top + "d/inits.m4s"]); self.assertEqual(m.first_pieces(plan)[1::2], [top + "d/v-3.m4s", top + "d/s-3.m4s"])      # a third into it
        for bad in ("#EXT-X-KEY:METHOD=AES-128\n" + rows("v"), rows("v").replace("d/v-4", "https://else.where/v-4"), rows("v", 2), rows("v").replace("#EXT-X-MAP", "#NO")): m.PLANS.clear(); m.PIECES.clear(); net[top + "film.m3u8"] = bad.encode(); self.assertIsNone(m.film_plan(uri))
        m.PLANS.clear(); m.PIECES.clear(); net[top + "film.m3u8"] = rows("v").encode()
        # parts of one file, as in Microsoft's store: only those are asked for
        far = m.MSFILMS + "0/film.mp4"; net[far] = bytes(range(100)); net[m.MSFILMS + "0/l.m3u8"] = f'#EXTM3U\n#EXT-X-MAP:URI="{far}",BYTERANGE="10@0"\n#EXTINF:6,\n#EXT-X-BYTERANGE:20@10\n{far}\n#EXTINF:6,\n#EXT-X-BYTERANGE:30\n{far}\n'.encode()
        h, l, _ = m.listed(m.MSFILMS + "0/l.m3u8", m.film_home(m.MSFILMS + "1/x.m3u8")); self.assertEqual((h, l), (far + "#0-9", [far + "#10-29", far + "#30-59"])); self.assertEqual(m.piece(l[1]), bytes(range(30, 60))); self.assertEqual(got[-1], (far, "bytes=30-59")); net[far] = b"short"; self.assertRaises(OSError, m.piece, l[0])
        # two who want the same wait for one answer
        slow = m.pull; m.pull = lambda *a: (time.sleep(.1), slow(*a))[1]; got.clear(); m.PIECES.clear(); two = [threading.Thread(target=m.piece, args=(uri,)) for _ in range(4)]; [t.start() for t in two]; [t.join() for t in two]; self.assertEqual(len(got), 1); m.pull = slow
        # the first seconds: kept, read without a connection, loaded again if they are damaged, and gone with the saved trailers
        m.PIECES.clear(); m.begun_film(uri, False); self.assertFalse(os.path.exists(m.start_at(uri))); self.assertEqual(m.begun_film(uri, True), plan); f = m.start_at(uri); self.assertEqual(os.listdir(m.HOARD), [os.path.basename(f)]); self.assertEqual(m.saved_films(), (0, os.path.getsize(f)))
        m.PLANS.clear(); m.PIECES.clear(); got.clear(); kept = dict(net); net.clear(); self.assertEqual(m.begun_film(uri, True), plan); self.assertEqual(m.piece(top + "d/v-3.m4s"), kept[top + "d/v-3.m4s"]); self.assertEqual(got, []); m.PLANS.clear(); m.PIECES.clear(); self.assertRaises(OSError, m.begun_film, uri, False)
        put(f, open(f, "rb").read()[:-9]); m.PLANS.clear(); m.PIECES.clear()
        with mock.patch.object(sys, "stderr"): self.assertRaises(OSError, m.begun_film, uri, True); net.update(kept); self.assertEqual(m.begun_film(uri, True), plan)
        [put(f"{m.HOARD}/{k}.start", b"12") for k in range(5)]; put(m.HOARD + "/x.start.1.new", b"1"); put(m.saved_at(uri), b"12345")
        with mock.patch.object(m, "BEGINNINGS", 3): m.drop_oldest(10 ** 9); self.assertEqual(len([x for x in os.listdir(m.HOARD) if x.endswith(".start")]), 3); self.assertIn("x.start.1.new", os.listdir(m.HOARD)); self.assertEqual(m.saved_films()[0], 1)
        m.begin_anew(uri); self.assertNotIn(uri, m.PLANS); m.drop_oldest(0); self.assertEqual(os.listdir(m.HOARD), [])
        # whoever only saves waits for the one that is looked at
        m.HASTE.add("film"); t = time.monotonic(); threading.Timer(.15, m.HASTE.clear).start(); m.after_you(lambda: True); self.assertGreater(time.monotonic() - t, .1); m.HASTE.add("me"); m.after_you(lambda: True, "me"); m.HASTE.add("film"); m.after_you(lambda: False)
        # asked for too early, as right after a game: remembered. Failed: again soon, and then more and more seldom
        a = type("A", (), {"learn": m.Launcher.learn, "learning": False, "unlearned": False, "games": [], "hidden": set(), "unsure": False})(); a.learn(); self.assertTrue(a.unlearned); a.unlearned = False; a.games = [{"id": "steam:7", "group": "Steam"}]; a.unsure = True; a.learn(); self.assertTrue(a.unlearned)
        b = m.Behind(None); waits = []
        for _ in range(7): b.fail("x"); waits.append(round(300 - time.monotonic() + b.bad["x"]))
        self.assertEqual(waits, [3, 6, 12, 25, 60, 300, 300])
    def test_downloads(self):
        """How far Steam's downloads are on Linux, from its log and from what its program has written; and what happens when one is whole: its banner, and the circle on the tab Downloads."""
        import time; S = self.home + "/.steam/steam"; steam(S, self.home + "/lib"); m = self.load("linux"); now = time.time(); log = S + "/logs/content_log.txt"; at = lambda s: time.strftime("[%Y-%m-%d %H:%M:%S] ", time.localtime(now + s)); os.makedirs(S + "/logs")
        def says(*l):
            with open(log, "a") as f: f.write("".join(at(s) + x + "\n" for s, x in l))
        self.assertEqual(m.steam_tale(), {}); says((-9, "AppID 7 update started : download 0/700, store 0/0, reuse 0/0, delta 0/0, stage 0/1000"), (-9, "AppID 7 App update changed : Running Update,Downloading,Staging,"), (-5, "Current download rate: 0.000560 Mbps")); d = m.steam_tale()[7]
        self.assertEqual((d["got"], d["put"], d["on"], len(d["rates"])), ((0, 700), (0, 1000), True, 1)); self.assertTrue(abs(d["since"] - now + 9) < 2); size = os.path.getsize(log); self.assertEqual(m.steam_tale.at, size)
        with open(log, "a") as f: f.write(at(0) + "AppID 7 App update chan")          # half a line: read once it is whole
        self.assertTrue(m.steam_tale()[7]["on"]); self.assertEqual(m.steam_tale.at, size)
        with open(log, "a") as f: f.write("ged : None\n")
        self.assertFalse(m.steam_tale()[7]["on"]); put(log, at(0) + "AppID 8 update started : download 50/100\n"); self.assertEqual({k: v["put"] for k, v in m.steam_tale().items()}, {8: (50, 100)})      # a new, shorter log
        job = lambda since=now, done=0, rates=(): {"since": since, "got": (0, 700), "put": (done, 1000), "on": True, "rates": list(rates)}; share = m.steam_share
        self.assertEqual(share(None, (1, 1), now), (None, None)); self.assertEqual(share({**job(), "put": (0, 0)}, (1, 1), now), (None, None))
        x, h = share(job(), (5000, 90), now); self.assertEqual(x, 0); x, h = share(job(), (5400, 95), now + 2, h); self.assertAlmostEqual(x, .4); x, h = share(job(), (5400, 590), now + 4, h); self.assertAlmostEqual(x, .5)      # whichever count grew more
        x, h = share(job(), (99999, 590), now + 6, h); self.assertEqual(x, .99); x, h = share(job(), (10, 0), now + 8, h); self.assertEqual(x, .99)      # never whole by this alone, and Steam started again takes nothing away
        x, h = share(job(now, 300), (100, 0), now); self.assertAlmostEqual(x, .3); self.assertAlmostEqual(share(job(now, 300), (200, 0), now + 2, h)[0], .4)      # gone on after a pause
        x, h = share(job(now - 10), (9000, 0), now); self.assertIsNone(x); self.assertAlmostEqual(share(job(now - 10), (9040, 0), now + 2, h)[0], .24)      # begun before All Games was opened: made up for from how fast it is now
        self.assertAlmostEqual(share(job(now - 10, rates=[35.]), (9000, 0), now)[0], .5)      # or by Steam's own word
        # two games at once: only the one Steam works on moves, one that was stopped says so
        a = type("A", (), {"far_along": m.Launcher.far_along, "flow_of": m.Launcher.flow_of})(); tale = {1: job(), 2: {**job(), "on": False}}; coming = [(1, "One", None, 0), (2, "Two", None, 0), (3, "Three", None, 0)]; n = [(0, 0)]
        with mock.patch.multiple(m, steam_tale=lambda: tale, steam_wrote=lambda: n[0]):
            a.far_along(coming, set()); n[0] = (250, 0); out = {c[0]: c[2:] for c in a.far_along(coming, set())[0]}; self.assertEqual(out, {1: (.25, 700), 2: (None, 700), 3: (None, 0)})
            tale[1]["on"] = False; n[0] = (900, 0); self.assertEqual(a.far_along(coming, set())[0][0][2], .25); self.assertEqual((a.flow_of(1), 2 in a.halted), ("paused", False))
        # whole: counted until the tab was open in front, and the banner until the page was opened again or the game started
        b = type("B", (), {k: getattr(m.Launcher, k) for k in ("come", "made_it", "arrivals", "bell_seen", "on_page", "unwrap", "remember")})(); b.__dict__.update(coming={1: .9, 2: None}, bell=set(), rang=set(), games=[{"id": "steam:1"}, {"id": "steam:5"}], group="All", win=mock.Mock(), view="grid", boxes=[], played={}, save=mock.Mock(), here_id=lambda: "getsteam:1")
        b.come([(2, "Two", .1, 9)], {1, 5}); self.assertEqual((set(m.JUST), b.bell, b.fresh, b.coming), ({"steam:1"}, {"steam:1"}, "steam:1", {2: .1})); b.bell_seen(); self.assertEqual(b.bell, {"steam:1"}); b.group = m.LOADS; b.win.is_active.return_value = False; b.bell_seen(); self.assertEqual(b.bell, {"steam:1"})
        b.win.is_active.return_value = True; b.bell_seen(); self.assertEqual((b.bell, b.arrivals()), (set(), {"steam:1"})); b.group = "All"; b.bell_seen(); self.assertEqual(b.arrivals(), set())
        clock = [100.]; later = []; game = lambda i: {"id": i}
        with mock.patch.object(m.time, "monotonic", lambda: clock[0]), mock.patch.object(m.GLib, "timeout_add", lambda _ms, f, *x: later.append((f, x))):
            def visit(i, stay=5): b.on_page(game(i)); clock[0] += stay
            visit("getsteam:1"); visit("steam:1"); visit("steam:5"); self.assertEqual(later, []); visit("steam:1", .2); visit("steam:5"); self.assertEqual(later, []); visit("steam:1"); self.assertEqual(later, []); visit("steam:5"); self.assertEqual(len(later), 1)      # the visit it came in, one passed by, and a real one
        later[0][0](*later[0][1]); self.assertEqual(m.JUST, set()); m.JUST.add("steam:5")
        try: b.remember({"id": "steam:5"})
        except AttributeError: pass                                          # the rest of it belongs to the window
        self.assertEqual(m.JUST, set())
    def test_steam_answers(self):
        """Steam's questions on Linux: seen in a picture of its window, answered with the drive that was chosen, and left to the user where they can't be."""
        m = self.load("linux")
        class Question:
            """A window of Steam's, drawn as it draws them. low: how far it is scrolled, and how far it can be."""
            def __init__(self, wide, high, drives=0, on=0, blue=True, room=0, top=245, tint=lambda c: c): self.__dict__.update(tint=tint, wide=wide, high=high, drives=drives, on=on, blue=blue, room=room, low=0, top=top, told=[])
            def parts(self): y = self.high - 58 + self.room - self.low; return [(24, self.top + 50 * i - self.low, 516, 46, (26, 159, 255) if i == self.on else (35, 38, 46)) for i in range(self.drives)] + [(24, y, 256, 32, (57, 153, 236) if self.blue else (47, 51, 59)), (284, y, 516, 32, (61, 68, 80))]
            def picture(self):
                rows = [bytearray(bytes((53, 46, 43, 255)) * self.wide) for _ in range(self.high)]
                for a, y, b, h, c in self.parts():
                    R, G, B = self.tint(c)
                    for r in rows[max(0, y):max(0, min(self.high - 24 * bool(self.room), y + h))]: r[a * 4:b * 4] = bytes((B, G, R, 255)) * (b - a)
                return self.wide, self.high, b"".join(rows), self.wide * 4
            def click(self, x, y):
                n = next((i for i, (a, t, b, h, _) in enumerate(self.parts()) if a <= x < b and t <= y < t + h), None)
                if n is not None and n < self.drives: self.on = n; self.told.append(n)
                elif n == self.drives and self.blue: self.told.append("yes")
        def answer(q, plan, title, seconds=12.):
            clock = [0.]; asked = []; windows = {}
            class Hands:
                close = lambda s: None; front = lambda s, w: True; mouse = lambda s: (0, 0); move = lambda s, *a: None; at = lambda s, w, x, y, to=None: (x, y, 0); look = lambda s, w: q.picture(); tops = lambda s: {} if "yes" in q.told else {7: (q.wide, q.high, title)}
                def click(s, w, x, y): q.click(x, y); return True
                def button(s, n, down): q.low = min(q.room, q.low + 40) if n == 5 and down else q.low
            with mock.patch.object(m, "Hands", Hands), mock.patch.object(m, "steam_titles", lambda: {"install": {"Installieren"}, "remove": {"Deinstallieren"}, "terms": {"EULA"}}), mock.patch.object(m.time, "monotonic", lambda: clock[0]), mock.patch.object(m.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s)):
                done = m.steam_answer({}, plan, lambda: "yes" in q.told or clock[0] > seconds, asked.append); return q.told, asked
        self.assertEqual(answer(Question(540, 224), None, "Deinstallieren"), (["yes"], [])); self.assertEqual(answer(Question(540, 480, 1), {"drive": 0, "of": 1}, "Installieren"), (["yes"], []))
        self.assertEqual(answer(Question(540, 480, 2), {"drive": 1, "of": 2}, "Installieren"), ([1, "yes"], [])); self.assertEqual(answer(Question(540, 480, 4, room=150), {"drive": 2, "of": 4}, "Installieren"), ([2, "yes"], []))      # the button is further down
        self.assertEqual(answer(Question(540, 480, 2, blue=False), {"drive": 0, "of": 2}, "Installieren"), ([], [7, None])); self.assertEqual(answer(Question(540, 480, 2), {"drive": 0, "of": 3}, "Installieren"), ([], [7, None]))      # no room there; or other drives than All Games knows of
        self.assertIn("2 drives in sight", open(m.DATA + "/steam-window.txt").read()); self.assertEqual(struct.unpack(">II", open(m.DATA + "/steam-window.png", "rb").read()[16:24]), (540, 480))      # why, for whoever wants to know
        self.assertEqual(answer(Question(540, 480, 3, tint=lambda c: (round(.75 * c[0] + .25 * c[1]), round(.03 * c[0] + .97 * c[1]), round(.02 * c[0] + .06 * c[1] + .92 * c[2]))), {"drive": 2, "of": 3}, "Installieren"), ([2, "yes"], []))      # a screen with a color profile of its own
        self.assertEqual(answer(Question(540, 480, 3), {"drive": 0, "of": 1}, "Installieren"), (["yes"], [])); a, b, gone = (self.home + "/" + x for x in ("one", "two", "gone")); [os.makedirs(x + "/steamapps") for x in (a, b)]; os.makedirs(gone); put(m.STEAM + "/steamapps/libraryfolders.vdf", "".join(f'"path"\t\t"{x}"\n' for x in (a, gone, b)).encode())      # only one drive is known here, so nobody chose another than Steam did
        self.assertEqual([x[2] for x in m.steam_places()], [a, b]); self.assertEqual(m.steam_counts({"drive": 1, "of": 2, "place": b}), {2: 1, 3: 2})
        for n in (2, 3): self.assertEqual(answer(Question(540, 480, n), {"drive": 1, "of": 2, "place": b}, "Installieren"), ([n - 1, "yes"], []))      # the last one, whether or not Steam still shows the one that is gone
        self.assertEqual(answer(Question(540, 480), {"drive": 0, "of": 1}, "EULA"), ([], [7, None])); self.assertEqual(answer(Question(540, 224), None, "Something else"), ([], []))      # its terms are the user's to read; and a window that isn't that question isn't touched
        with mock.patch.dict(os.environ, {"WAYLAND_DISPLAY": "wayland-0"}): self.assertFalse(m.answers_steam())
        self.assertEqual(self.load("win32").answers_steam(), True); self.assertEqual(self.load("darwin").answers_steam(), False)
    def test_every_drive(self):
        """Games anywhere on a Windows drive, a stick and a memory card: found by what is in the files, and nothing else is taken for one. Away with the drive, away with its games."""
        T = self.home + "/drives"; gba = bytes(0xb2) + b"\x96" + bytes(0x400); pe = b"MZ" + bytes(58) + struct.pack("<I", 64) + b"PE\0\0" + bytes(200); W = T + "/Windows"; nes = b"NES\x1a" + bytes(0x6000)
        put(W + "/Users/Me/Downloads/Sky Race (English translation).gba", gba); put(W + "/Games/Deep Cave/Deep Cave.exe", pe); put(W + "/Games/Deep Cave/Deep Cave_Data/level0"); put(W + "/Program Files (x86)/Tool/Tool.exe", pe)
        for x in ("/Windows/System32/a.gba", "/ProgramData/b.gba", "/$Recycle.Bin/c.gba", "/Users/Me/AppData/Local/d.gba"): put(W + x, gba)
        put(W + "/src/chair.3ds", b"MM"); put(W + "/src/README.md", b"# hi"); put(W + "/src/md/notes.md", b"# hi"); put(W + "/src/form.vb", b"Public Class")
        put(T + "/Stick/a/b/c/Red Hero (USA).nes", nes); put(T + "/Card/Roms/PS/Long Road (Disc 1).cue", b"x"); put(T + "/Card/Roms/PS/Long Road (Disc 2).cue", b"x"); put(T + "/Card/Roms/GBA/Tiny Farm (USA).gba", b"x"); os.symlink(W, T + "/Stick/round")
        import zipfile; os.makedirs(T + "/Stick/more")
        with zipfile.ZipFile(T + "/Stick/more/Blue Hero (USA).zip", "w") as z: z.writestr("Blue Hero (USA).nes", nes)
        with zipfile.ZipFile(T + "/Stick/more/holiday.zip", "w") as z: z.writestr("beach.jpg", b"x")
        m = self.load("linux"); there = [T + "/Windows", T + "/Stick", T + "/Card"]
        with mock.patch.object(m, "searched_places", lambda: there), mock.patch.object(m, "USUAL_ROMS", [self.home + "/Games/ROMs"]):
            m.every_drive.mine = True; m.every_drive.busy = True; m.every_drive.found = {}
            for d in there: b = m.comb(d, lambda both: None, there); m.every_drive.found[d] = {"games": b[0], "pcs": b[1], "free": m.free_on(d), "at": 1}
            g = self.games(m); mine = {n for n, x in g.items() if str(x.get("file")).startswith(T)}; self.assertEqual(mine, {"Sky Race", "Deep Cave", "Red Hero", "Blue Hero", "Long Road", "Tiny Farm"})
            self.assertEqual(m.reach(["flatpak", "run", "a.b", "x"], ["/away/n/a.nes"]), ["flatpak", "run", "--filesystem=/away/n", "a.b", "x"]); self.assertEqual(m.reach(["wine", "x"], ["/away/a"]), ["wine", "x"])
            there.remove(T + "/Stick"); m.pc_folder.at = -99.; self.assertNotIn("Red Hero", self.games(m)); put(m.STATE, json.dumps({"drives": False})); m.pc_folder.at = -99.; self.assertNotIn("Sky Race", self.games(m))
        says = {"blockdevices": [{"path": "/dev/a", "type": "disk", "size": 9 << 30, "children": [dict(path=f"/dev/a{n}", type="part", size=9 << 30, fstype=k, label=l, parttype=p, mountpoint=at) for n, k, l, p, at in ((1, "vfat", "SYSTEM", "c12a7328-f81f-11d2-ba4b-00a0c93ec93b", None), (2, "ntfs", "Windows", "x", None), (3, "ext4", None, "x", "/"), (4, "ntfs", "Recovery", "x", None), (5, "swap", None, "x", None), (6, "BitLocker", None, "x", None))]}]}
        with mock.patch.object(m.subprocess, "run", return_value=mock.Mock(stdout=json.dumps(says))): self.assertEqual([x[0] for x in m.shut_drives()], ["/dev/a2", "/dev/a6"])
    def test_greeting(self):
        """The first start's sheets come: a setting for Windows' stores once had the same name as the mark that says whether they were shown, and no new user got covers or trailers. And no comment has swallowed the code after it."""
        import ast, io, tokenize
        for f in ("game-launcher", "game-artwork"):
            text = open(f"{REPO}/bin/{f}", encoding="utf-8").read(); self.assertNotIn("self.scanned = s.get", text); self.assertNotIn("self.hello and not self.ready", text)
            for x in tokenize.generate_tokens(io.StringIO(text).readline):
                w = x.string.lstrip("# ").split(" ") if x.type == tokenize.COMMENT and x.start[0] > 5 else []
                for i in range(len(w)):
                    rest = " ".join(w[i:])
                    if "self." not in rest and "lambda" not in rest: break
                    try: ast.parse(rest)
                    except (SyntaxError, ValueError): continue
                    self.fail(f"{f}:{x.start[0]}: {rest[:80]}")
    def test_simple(self):
        """The simple screen: none of its names is one that another part of the window has already (one was, and then no key worked), its short menu has lines that there are, and descriptions end where a sentence does."""
        import ast; m = self.load("linux"); text = open(f"{REPO}/bin/game-launcher", encoding="utf-8").read(); classes = {c.name: c for c in ast.parse(text).body if isinstance(c, ast.ClassDef)}
        names = {k: {x.name for x in c.body if isinstance(x, ast.FunctionDef)} for k, c in classes.items()}; parts = [b.id for b in classes["Launcher"].bases if isinstance(b, ast.Name)]; self.assertIn("Simple", parts)
        for p in ["Launcher", *parts]: p == "Simple" or self.assertEqual(names["Simple"] & names[p] - {"recall"}, set(), p)
        for line in m.SHORT_MENU: self.assertGreater(text.count(f'"{line}"') + text.count(f'"{line}\\u2026"'), 1, line)
        self.assertEqual(m.in_short("One. Two is longer. " + "Three " * 60), "One. Two is longer."); long = m.in_short("word " * 90); self.assertTrue(len(long) < 235 and long.endswith("word\u2026"), long); self.assertEqual(m.in_short(""), "")
    def test_web_games(self):
        """Web games: which browser shows them, what a controller's keys become, that a page can ask for nothing else, the line to the browser, and that the cloud services are gone, also from an older list."""
        import re, socket, struct, threading, types; m = self.load("linux"); text = open(f"{REPO}/bin/game-launcher", encoding="utf-8").read(); self.assertNotIn("play.geforcenow.com", text)
        with tempfile.TemporaryDirectory() as d:
            m.OFFERS = d + "/offers.json"; one = {"id": "offer:web:known.wordle", "name": "Wordle", "page": "https://x.org/", "web": True, "row": "Well-known web games"}; json.dump({"games": [one, {**one, "id": "offer:web:known.gfn", "name": "GeForce NOW", "row": "Play in the cloud"}]}, open(m.OFFERS, "w")); self.assertEqual([g["name"] for g in m.offers()], ["Wordle"])
            have = {}; m.shutil = types.SimpleNamespace(**{**vars(m.shutil), "which": have.get}); m.installed = lambda a: a in have; real = d + "/firefox"; open(real, "wb").write(b"x" * 9000); snap = d + "/chromium-browser"; open(snap, "w").write("#!/bin/sh\nexec /snap/bin/chromium \"$@\"\n")
            self.assertIsNone(m.web_browser()); have["firefox"] = real; self.assertEqual(m.web_browser(), ([real], m.WEB_HOME + "/firefox", False)); have.update({"flatpak": "/usr/bin/flatpak", "org.chromium.Chromium": 1}); self.assertEqual(m.web_browser(), (["flatpak", "run", "org.chromium.Chromium"], m.HOME + "/.var/app/org.chromium.Chromium/all-games", True))
            have["chromium-browser"] = snap; self.assertEqual(m.web_browser(), ([snap], m.HOME + "/snap/chromium/common/all-games", True)); m.WEB_HOME = d
            said = []; g = m.WebGame({"id": "own:a", "name": "A"}, "https://x.org/", False, None); g.main = "one"; g.line = types.SimpleNamespace(ask=lambda what, on=None, **k: said.append((what, on, k))); pages = {"one": "T1", "two": "T2"}
            g.does("one", pages, "k", "Up", True); self.assertEqual((said[-1][0], said[-1][2]["type"], said[-1][2]["key"], said[-1][2]["windowsVirtualKeyCode"]), ("Input.dispatchKeyEvent", "rawKeyDown", "ArrowUp", 38)); g.does("one", pages, "c", "Q"); self.assertEqual([(k["type"], k["key"], k["modifiers"]) for _, _, k in said[-2:]], [("keyDown", "Q", 8), ("keyUp", "Q", 8)])
            g.does("two", pages, "x"); self.assertEqual(said[-1][::2], ("Target.closeTarget", {"targetId": "T2"})); g.does("one", pages, "x"); self.assertEqual(said[-1][0], "Browser.close"); n = len(said); [g.does("one", pages, *a) for a in (("k", "F4", True), ("k", None, True), ("c", "two"), ("s", "other"), ("Browser.close",))]; self.assertEqual(len(said), n); g.does("one", pages, "s", "keys"); self.assertEqual(g.ways(), {"own:a": "keys"})
        for row in ("LOW", "HIGH"): self.assertEqual(len(json.loads(re.search(row + r' = ("(?:[^"\\]|\\.)*")', m.WEB_PAD)[1])), 48, row)
        s = socket.create_server(("127.0.0.1", 0)); port = s.getsockname()[1]; got = []
        def browser():
            c, _ = s.accept(); c.recv(4096); b = json.dumps({"webSocketDebuggerUrl": f"ws://127.0.0.1:{port}/devtools/browser/1"}).encode(); c.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: %d\r\n\r\n" % len(b) + b); c.close(); c, _ = s.accept(); c.recv(4096); c.sendall(b"HTTP/1.1 101 Switching Protocols\r\n\r\n\x01\x06{\"a\": "); c.sendall(b"\x89\x00\x80\x02" + b"1}"); long = json.dumps({"b": "x" * 70000}).encode(); c.sendall(b"\x81\x7f" + struct.pack(">Q", len(long)) + long); f = c.makefile("rb")
            for _ in range(3): a, n = f.read(2); n &= 127; n = struct.unpack(">H", f.read(2))[0] if n == 126 else struct.unpack(">Q", f.read(8))[0] if n == 127 else n; mask = f.read(4); got.append((a & 15, bytes(x ^ mask[i % 4] for i, x in enumerate(f.read(n)))))
            c.close()
        t = threading.Thread(target=browser, daemon=True); t.start(); l = m.Line(port); self.assertEqual(l.news(), {"a": 1}); self.assertEqual(len(l.news()["b"]), 70000); l.ask("Page.enable", "s1"); l.ask("Page.navigate", url="y" * 300); t.join(5); self.assertRaises(OSError, l.news); l.close(); s.close()
        self.assertEqual(got[0], (10, b"")); self.assertEqual(json.loads(got[1][1]), {"id": 1, "method": "Page.enable", "params": {}, "sessionId": "s1"}); self.assertEqual(json.loads(got[2][1])["params"]["url"], "y" * 300)
    def test_asking(self):
        """One site that says "too many questions" is left alone, and the others go on; what several games need is asked for once."""
        import urllib.error; m = self.load("linux"); asked = []
        def pull(url, *a, **k):
            asked.append(url)
            if "wikidata" in url: raise urllib.error.HTTPError(url, 429, "Too many", {"Retry-After": "40"}, None)
            return b'{"items": [{"type": "app", "id": 7, "name": "Star Miner"}]}', {}
        with mock.patch.object(m, "pull", pull):
            for _ in range(3): self.assertRaises(m.Later, m.ask, "data", x=1)
            self.assertEqual(len(asked), 1); g = {"id": "gog:1", "name": "Star Miner\u2122", "group": "GOG"}; self.assertEqual([m.in_shop(g), m.in_shop(g)], [7, 7]); self.assertEqual(len(asked), 2)
        done = []; self.assertRaises(ZeroDivisionError, m.crew, lambda n: done.append(1 // n), [2, 0, 1]); self.assertEqual(sorted(done), [0, 1])
    def test_pc_folder(self):
        """The folder PC among the ROMs: what can be played on each system, how it starts, and what is gone."""
        h = self.home; top = h + "/Games/ROMs/"; P = top + "PC/"; pe = b"MZ" + bytes(58) + struct.pack("<I", 64) + b"PE\0\0"; dos = b"MZ" + bytes(100); elf = b"\x7fELF" + bytes(20)
        put(P + "Rock Run/RockRun.exe", pe); put(P + "Rock Run/setup.exe", pe); put(P + "Rock Run/RockRun.x86_64", elf); put(P + "Two Ways v1.2/bin/Two Ways.exe", pe); put(P + "Two Ways v1.2/start.sh", "#!/bin/sh\n")
        put(P + "Penguin/Penguin.AppImage", elf); put(P + "Penguin/penguin", elf); put(P + "Old Maze/MAZE.EXE", dos); put(P + "Loose Star.exe", pe); put(P + "Link.lnk", b"L"); put(P + "Mine/mine.exe", pe); put(top + "dos/Dig/DIG.COM", b"x"); put(top + "dos/Dig/SETUP.EXE", dos); app(P + "Pear.app", "pear"); app(P + "Plum/Plum.app", "plum")
        for p, want in (("linux", {"Rock Run", "Two Ways", "Penguin", "Loose Star"}), ("darwin", {"Pear", "Plum"}), ("win32", {"Rock Run", "Two Ways", "Loose Star", "Link"})):
            env = {"LOCALAPPDATA": h + "/L", "APPDATA": h + "/R", "ProgramFiles": h + "/PF", "SystemDrive": h + "/C"}
            with mock.patch.object(subprocess, "run"): m = self.load(p, env)
            os.makedirs(m.DATA, exist_ok=True); m.keep_own({"1": {"name": "Mine", "how": "program", "file": (P + "Mine/mine.exe").replace("/", "\\") if p == "win32" else P + "Mine/mine.exe"}})
            with mock.patch.object(m, "USUAL_ROMS", [h + "/Games/ROMs"]), mock.patch.dict(os.environ, env):
                g = {x["name"]: x for x in m.pc_folder_games()}; self.assertEqual(set(g), want, p); d = {x["name"]: x for x in m.rom_games() if x["system"] == "dos"}; self.assertEqual(set(d), {"Old Maze", "Dig"}); self.assertEqual(d["Dig"]["file"], top + "dos/Dig/DIG.COM"); self.assertIn("dosbox_pure_libretro" + m.LIB, " ".join(d["Dig"]["cmd"]))
                if p == "linux": self.assertEqual(g["Rock Run"]["cmd"], [P + "Rock Run/RockRun.x86_64"]); self.assertIn("wine", g["Loose Star"]["cmd"]); continue
                if p == "darwin": self.assertEqual(g["Plum"]["cmd"], ["open", P + "Plum/Plum.app"]); continue
                self.assertEqual(g["Rock Run"]["cmd"], ["open", P + "Rock Run/RockRun.exe", "", P + "Rock Run"]); self.assertEqual(g["Two Ways"]["cmd"][1], P + "Two Ways v1.2/bin/Two Ways.exe"); self.assertEqual(g["Two Ways"]["folder"], P + "Two Ways v1.2"); self.assertNotIn("folder", g["Loose Star"])
                self.assertIsNone(m.trouble(g["Rock Run"])); self.assertEqual(m.launch(g["Rock Run"], "-windowed")[0], ["open", P + "Rock Run/RockRun.exe", "-windowed", P + "Rock Run"]); self.assertEqual(m.gone(g["Rock Run"]), ""); os.remove(P + "Rock Run/RockRun.exe"); m.pc_folder.at = -99.; self.assertEqual(m.gone(g["Rock Run"]), "gone")
                self.assertEqual(m.gone(d["Dig"]), ""); os.remove(top + "dos/Dig/DIG.COM"); self.assertEqual(m.gone(d["Dig"]), "gone"); self.assertEqual(m.gone({"id": "rom:nes:x", "file": "Q:/ROMs/nes/x.nes"}), "drive"); m.rom_folders(); self.assertNotIn("Linux", open(top + "Which folder is which.txt").read()); self.assertEqual(m.KEPT, m.CACHE)
    def test_gone_and_films(self):
        """Uninstalled games of stores and of Steam, on Windows; and videos beside the ROMs."""
        h = self.home; env = {"LOCALAPPDATA": h + "/L", "ProgramFiles": h + "/PF", "ProgramFiles(x86)": h + "/PF86", "ProgramData": h + "/D", "APPDATA": h + "/R"}; S = h + "/PF86/Steam"; steam(S, h + "/lib"); self.item(h + "/D/Epic", "Orbit")
        with mock.patch.object(subprocess, "run"): m = self.load("win32", env)
        with mock.patch.dict(os.environ, env), mock.patch.object(m, "registry_keys", lambda k, only=(): []), mock.patch.object(m, "opens", return_value=True):
            g = self.quiet(m)[0]; self.assertEqual(m.gone(g["Orbit"]), ""); __import__("shutil").rmtree(h + "/Epic/Orbit"); self.assertEqual(m.gone(g["Orbit"]), "gone"); f = h + "/lib/steamapps/appmanifest_1000.acf"; self.assertEqual(m.gone(g["Star Miner"]), "")
            put(f, open(f).read().replace('"StateFlags" "4"', '"StateFlags" "1026"')); self.assertEqual(m.gone(g["Star Miner"]), "busy"); os.remove(f); self.assertEqual(m.gone(g["Star Miner"]), "gone")
            r = m.rom_folder(); put(r + "/nes/videos/Block Hero (USA)-video.mp4"); put(os.path.dirname(r) + "/downloaded_media/gc/videos/Wind Isle (USA).mp4"); found = m.local_films(self.quiet(m)[0].values()); self.assertEqual(sorted(os.path.basename(x) for x in found.values()), ["Block Hero (USA)-video.mp4", "Wind Isle (USA).mp4"])
    def test_pages_and_saved(self):
        """A game's page in its store, saved trailers and files of one's own, and nothing from Linux's software manager elsewhere."""
        h = self.home; env = {"LOCALAPPDATA": h + "/L", "ProgramFiles(x86)": h + "/PF86", "ProgramFiles": h + "/PF", "APPDATA": h + "/R", "ProgramData": h + "/D"}; put(h + "/PF86/Steam/steam.exe"); s = {"id": "steam:7", "name": "A B"}; found = []
        for p, open_, start in (("linux", "xdg-open", ["steam"]), ("darwin", "open", ["open"]), ("win32", "open", [h + "/PF86/Steam/steam.exe"])):
            with mock.patch.object(subprocess, "run"): m = self.load(p, env)
            self.assertEqual(m.page_of(s), ("Steam", start + ["steam://nav/games/details/7"])); self.assertEqual(m.page_of({"id": "heroic:gog:5", "name": "A B"}), ("GOG", [open_, "https://www.gog.com/en/games?query=A%20B"])); self.assertIsNone(m.page_of({"id": "rom:nes:x", "name": "x"})); self.assertIsNone(m.page_of(None))
            if p != "linux": self.assertEqual(m.page_of({"id": "epic:x", "name": "A B"})[0], "Epic Games"); self.assertEqual(m.page_of({"id": "ea:1", "name": "A B", "group": "EA"}), ("EA", ["open", "https://www.ea.com/search?q=A%20B"])); self.assertIsNone(m.page_of({"id": "riot:lion.live", "name": "x", "group": "Riot Games"}))
            with mock.patch.object(m, "installed_games", lambda: found.append(p) or []), mock.patch.dict(os.environ, env): self.quiet(m)
            u = "https://x.y/a/film.m3u8"; self.assertIsNone(m.saved_film(u)); put(m.saved_at(u), b"12345"); put(m.HOARD + "/half.mp4.video", b"1"); self.assertEqual(m.saved_films(), (1, 5)); self.assertTrue(m.file_of(m.saved_film(u)).startswith(m.HOARD + "/")); self.assertTrue(m.HOARD.startswith(m.CACHE))
            m.drop_oldest(0); self.assertEqual((m.saved_films(), os.listdir(m.HOARD)), ((0, 0), []))
            f = h + "/new.wav"; put(f, b"RIFF"); m.keep_sound("move", f); self.assertEqual(os.path.basename(m.own_sounds()["move"]), "move.wav"); self.assertEqual(m.own_titles(), {"move": "new.wav"})
            with mock.patch.object(m.Gio.File, "new_for_path", side_effect=m.GLib.Error("no trash")), mock.patch.object(m, "recycle", side_effect=OSError(5, "no bin")): m.keep_sound("move", "")
            self.assertEqual(m.own_sounds(), {}); self.assertTrue(os.path.exists(m.DATA + "/sounds/move.wav.old"))
        self.assertEqual(found, ["linux"])
        with mock.patch.object(m.GLib, "filename_from_uri", return_value=("C:\\a\\b.mp4", None)): self.assertEqual(m.file_of("file:///C:/a/b.mp4"), "C:/a/b.mp4")
    def test_xinput(self):
        with mock.patch.object(subprocess, "run"): m = self.load("win32", {"LOCALAPPDATA": self.home + "/L"})
        seen = []; pad = m.XPad(seen.append); now = {"b": 0, "lt": 0, "x": 0, "y": 0}
        class Lib:
            def XInputGetState(self, n, b):
                if n: return 1167
                b.raw = struct.pack("<IHBBhhhh", 1, now["b"], now["lt"], 0, now["x"], now["y"], 0, 0); return 0
        pad.lib = Lib(); now["b"] = 0x1000; pad.poll(); self.assertEqual(seen, [])                      # held since before
        now["b"] = 0; pad.poll(); now["b"] = 0x1000; pad.poll(); pad.poll(); self.assertEqual(seen, ["play"]); now.update(b=0, lt=200); pad.poll(); pad.poll(); self.assertEqual(seen, ["play", "letter-"]); self.assertTrue(pad.pulled)
        now.update(lt=0, b=0x100); pad.poll(); self.assertFalse(pad.pulled); now["b"] = 0x200; pad.poll(); self.assertEqual(seen[2:], ["system-", "system+"]); del seen[2:]; now["b"] = 0
        now.update(lt=0, y=30000); pad.poll(); pad.poll(); self.assertEqual(seen[2:], ["up"]); now["y"] = 0; pad.poll(); self.assertIsNone(pad.held); now["b"] = 8; pad.poll(); self.assertEqual(seen[-1], "right"); now["b"] = 0; pad.poll()
        now["lt"] = 200; pad.poll(); self.assertTrue(pad.pulled); pad.lib = type("Gone", (), {"XInputGetState": lambda *_: 1167})(); pad.poll(); self.assertFalse(pad.pulled)      # unplugged with the trigger held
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
    @unittest.skipUnless(sys.platform == "darwin" and __import__("shutil").which("clang"), "takes a Mac with Xcode's command line tools")
    def test_mac_start(self):
        """Game Artwork's own program hands over to the All Games beside it, also from a folder with a space. All Games' own is tried by packaging/macos/build.py."""
        r = os.path.realpath(self.home) + "/two apps/"; a = r + "Game Artwork.app/Contents/MacOS/Game Artwork"; g = r + "All Games.app/Contents/"; put(a); put(g + "Resources/bin/game-artwork"); put(g + "MacOS/All Games", '#!/bin/sh\nprintf "%s|" "$@"\n'); os.chmod(g + "MacOS/All Games", 0o755)
        subprocess.run(["clang", "-Wall", "-Werror", "-DARTWORK", REPO + "/packaging/macos/start.c", "-o", a, "-framework", "CoreFoundation"], check=True)
        said = subprocess.run([a, "-psn_0_1", "--now"], capture_output=True, text=True, check=True).stdout.split("|"); self.assertEqual(said[:3] + said[4:], ["-I", "-X", "utf8", "--now", ""]); self.assertTrue(os.path.samefile(said[3], g + "Resources/bin/game-artwork"))
if __name__ == "__main__": unittest.main(warnings="ignore")
