/* All Games.exe and Game Artwork.exe: start the Python program of that name (PROGRAM) with the Python in the runtime folder. */
#include <windows.h>
#include <wchar.h>
#ifndef FILES
#define FILES L""             /* the folder with runtime and app, if it isn't the one with the .exe */
#define TITLE L"All Games"
#endif
int WINAPI wWinMain(HINSTANCE a, HINSTANCE b, PWSTR args, int show) {
    static wchar_t here[32768], python[32768], line[98304]; STARTUPINFOW s = { sizeof s }; PROCESS_INFORMATION p; (void)a; (void)b; (void)show;
    DWORD n = GetModuleFileNameW(NULL, here, 32700); wchar_t *end = wcsrchr(here, L'\\');
    if (!n || n >= 32700 || !end) return 1;
    *end = 0; if (end - here > 32000 || wcslen(args) > 500) return 1;
    swprintf(python, 32768, L"%ls" FILES L"\\runtime\\bin\\pythonw.exe", here);
    swprintf(line, 98304, L"\"%ls\" -I -X utf8 \"%ls" FILES L"\\app\\bin\\start.py\" \"%ls" FILES L"\\app\\bin\\" PROGRAM L"\" %ls", python, here, here, args);
    static const wchar_t *others[] = { L"XDG_DATA_DIRS", L"XDG_CONFIG_DIRS", L"GSETTINGS_SCHEMA_DIR", L"GDK_PIXBUF_MODULE_FILE", L"GDK_PIXBUF_MODULEDIR", L"GI_TYPELIB_PATH", L"GTK_PATH", L"GTK_MODULES", L"GTK_EXE_PREFIX", L"GTK_DATA_PREFIX" };
    for (int i = 0; i < (int)(sizeof others / sizeof *others); i++) SetEnvironmentVariableW(others[i], NULL);      /* set for other GTK programs: they would lead to files that don't fit */
    if (!CreateProcessW(python, line, NULL, NULL, FALSE, 0, NULL, NULL, &s, &p)) {
        MessageBoxW(NULL, L"Some of its files are missing. Unpack the whole zip into one folder, or install it again.", TITLE, MB_ICONERROR); return 1; }
    AllowSetForegroundWindow(p.dwProcessId); CloseHandle(p.hThread); CloseHandle(p.hProcess); return 0;
}
