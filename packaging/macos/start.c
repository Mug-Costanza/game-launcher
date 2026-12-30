/* The Mac apps' own programs. All Games is a Python with everything it needs in Resources: opened by itself it runs game-launcher, and with an option of Python's first (one "-", such as -I) it is an ordinary Python, which is how the launcher starts its helpers.
   Game Artwork (built with -DARTWORK) has nothing inside: it hands over to the All Games beside it or in Applications. */
#include <CoreFoundation/CoreFoundation.h>
#include <limits.h>
#include <mach-o/dyld.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
static int say(CFStringRef text) { CFOptionFlags r; CFUserNotificationDisplayAlert(0, kCFUserNotificationStopAlertLevel, NULL, NULL, NULL, CFSTR("All Games"), text, NULL, NULL, NULL, &r); return 1; }
static int top(char *out) {                                                   /* the app's Contents folder */
    char raw[PATH_MAX]; uint32_t n = sizeof raw; if (_NSGetExecutablePath(raw, &n) || !realpath(raw, out)) return 0;
    for (int i = 0; i < 2; i++) { char *s = strrchr(out, '/'); if (!s) return 0; *s = 0; }
    return 1;
}
#ifdef ARTWORK
int main(int argc, char **argv) {
    char here[PATH_MAX], app[4][PATH_MAX + 64], prog[PATH_MAX + 128], script[PATH_MAX + 128]; const char *home = getenv("HOME");
    if (!top(here)) return 1;
    snprintf(app[0], sizeof app[0], "%s/../../All Games.app/Contents", here); snprintf(app[1], sizeof app[1], "/Applications/All Games.app/Contents"); snprintf(app[2], sizeof app[2], "%s/Applications/All Games.app/Contents", home ? home : "");
    char **a = calloc(argc + 6, sizeof *a); if (!a) return 1;
    for (int i = 0; i < 3; i++) {
        snprintf(prog, sizeof prog, "%s/MacOS/All Games", app[i]); snprintf(script, sizeof script, "%s/Resources/bin/game-artwork", app[i]);
        if (access(prog, X_OK) || access(script, R_OK)) continue;
        int n = 0; a[n++] = prog; a[n++] = "-I"; a[n++] = "-X"; a[n++] = "utf8"; a[n++] = script; for (int j = 1; j < argc; j++) if (strncmp(argv[j], "-psn_", 5)) a[n++] = argv[j];
        execv(prog, a);
    }
    return say(CFSTR("Game Artwork works together with All Games. Move both to the Applications folder, then open it again."));
}
#else
#include <Python.h>
int main(int argc, char **argv) {
    char res[PATH_MAX + 16], self[PATH_MAX + 32], v[PATH_MAX + 128]; char here[PATH_MAX];
    if (!top(here)) return 1;
    snprintf(res, sizeof res, "%s/Resources", here); snprintf(self, sizeof self, "%s/MacOS/All Games", here);
    static const char *others[] = { "GTK_PATH", "GTK_MODULES", "GTK_EXE_PREFIX", "GTK_DATA_PREFIX", "GDK_PIXBUF_MODULEDIR", "GSETTINGS_SCHEMA_DIR", "XDG_CONFIG_DIRS" };
    for (size_t i = 0; i < sizeof others / sizeof *others; i++) unsetenv(others[i]);      /* set for other GTK programs: they would lead to files that don't fit */
    snprintf(v, sizeof v, "%s/lib/girepository-1.0", res); setenv("GI_TYPELIB_PATH", v, 1);
    snprintf(v, sizeof v, "%s/lib/gdk-pixbuf-2.0/2.10.0/loaders.cache", res); setenv("GDK_PIXBUF_MODULE_FILE", v, 1);
    snprintf(v, sizeof v, "%s/lib/gtk-3.0/3.0.0/immodules.cache", res); setenv("GTK_IM_MODULE_FILE", v, 1);
    snprintf(v, sizeof v, "%s/share:/usr/local/share:/usr/share", res); setenv("XDG_DATA_DIRS", v, 1);
    char **a = calloc(argc + 6, sizeof *a); if (!a) return 1;
    int n = 0; a[n++] = self; snprintf(v, sizeof v, "%s/bin/game-launcher", res);
    if (argc < 2 || argv[1][0] != '-' || argv[1][1] == '-' || !strncmp(argv[1], "-psn_", 5)) { a[n++] = "-I"; a[n++] = "-X"; a[n++] = "utf8"; a[n++] = v; }
    for (int j = 1; j < argc; j++) if (strncmp(argv[j], "-psn_", 5)) a[n++] = argv[j];
    PyConfig c; PyConfig_InitPythonConfig(&c); c.write_bytecode = 0;          /* nothing is written into the app: that would break its seal */
    PyStatus s = PyConfig_SetBytesArgv(&c, n, a);
    if (!PyStatus_Exception(s)) s = PyConfig_SetBytesString(&c, &c.home, res);
    if (!PyStatus_Exception(s)) s = PyConfig_SetBytesString(&c, &c.executable, self);
    if (!PyStatus_Exception(s)) s = Py_InitializeFromConfig(&c);
    PyConfig_Clear(&c);
    if (PyStatus_Exception(s)) { if (!PyStatus_IsExit(s)) say(CFSTR("Some of its files are missing. Download All Games again.")); Py_ExitStatusException(s); }
    return Py_RunMain();
}
#endif
