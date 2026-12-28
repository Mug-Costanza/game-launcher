@echo off
rem Starts bin\game-launcher as it is in this folder, with the Python and GTK of an All Games build. Nothing is installed.
rem   "Run from source.bat"        as in the normal version
rem   "Run from source.bat" 3d     with OpenGL
rem Another build: set ALL_GAMES_BUILD to the folder that has "runtime" in it.
setlocal
cd /d "%~dp0"
title All Games from source
set "RUN="
for %%D in ("%ALL_GAMES_BUILD%" "%~dp0..\All Games" "%~dp0All Games" "%~dp0..\..\All Games" "%~dp0..\All Games 3D test\Files" "%~dp0..\3D test\All Games 3D test\Files" "%LOCALAPPDATA%\Programs\All Games") do if not defined RUN if exist "%%~D\runtime\bin\python.exe" set "RUN=%%~D\runtime\bin\python.exe"
rem ...and where "Extract all" in Windows puts them
cd ..
for /d %%D in (All-Games-*) do if not defined RUN for %%E in ("All Games" "All Games 3D test\Files") do if exist "%%~fD\%%~E\runtime\bin\python.exe" set "RUN=%%~fD\%%~E\runtime\bin\python.exe"
cd /d "%~dp0"
if not defined RUN goto missing
echo Python from: %RUN%
"%RUN%" -I -X utf8 -u "%~dp0packaging\windows\run-source.py" %*
goto end
:missing
echo No All Games build was found, and its Python and GTK are needed.
echo.
echo Do one of these, then start this again:
echo   - install All Games with All-Games-windows-setup.exe
echo   - unpack All-Games-1.1.0-windows.zip beside this folder, so that "All Games" is next to it
echo   - set ALL_GAMES_BUILD to the folder that has "runtime" in it
:end
echo.
pause
