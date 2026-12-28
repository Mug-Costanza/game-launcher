"""For "Run from source.bat": starts bin/game-launcher with this Python, and shows all it says in the console and in "source log.txt" at the top of the source."""
import os, subprocess, sys, time
top = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); env = dict(os.environ); three = "3d" in [a.lower() for a in sys.argv[1:]]
env["ALL_GAMES_COPY"] = " source"                                          # settings of its own, in %LOCALAPPDATA%\All Games source
env.pop("ALL_GAMES_GL", None); three and env.update(ALL_GAMES_GL="1"); env.setdefault("GST_DEBUG", "2"); env["GST_DEBUG_NO_COLOR"] = "1"      # GStreamer: errors and warnings
log = open(os.path.join(top, "source log.txt"), "w", encoding="utf-8")
def say(t): print(t, flush=True); log.write(t + "\n"); log.flush()
say(f"Started {time.strftime('%Y-%m-%d %H:%M:%S')}, {'with' if three else 'without'} OpenGL. Close the window to end it; Ctrl+C here ends it too.")
p = subprocess.Popen([sys.executable, "-I", "-X", "utf8", "-X", "faulthandler", "-u", os.path.join(top, "bin", "game-launcher")], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
try:
    for b in p.stdout: say(b.decode("utf-8", "replace").rstrip())
    code = p.wait() & 0xFFFFFFFF; say(f"Ended, code {code}" + (f" (0x{code:08X})" if code > 255 else ""))
except KeyboardInterrupt: p.kill(); say("Ended with Ctrl+C.")
