; The Windows installer, for this user only, so it asks for no administrator rights. Built by build.py, which sets VERSION, FILES and OUTPUT.
Unicode true
!include MUI2.nsh
!include FileFunc.nsh
Var UPDATING      ; 1 when All Games itself started this with /UPDATE: then it waits for All Games to close, asks nothing and opens it again
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\AllGames"
Name "All Games"
OutFile "${OUTPUT}"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\All Games"
InstallDirRegKey HKCU "${KEY}" "InstallLocation"
SetCompressor /SOLID lzma
SetCompressorDictSize 64      ; sees repeats across all of its files: 4% smaller than with the usual 8, for 64 MB of memory while installing
VIProductVersion "${VERSION}.0"
VIAddVersionKey ProductName "All Games"
VIAddVersionKey FileDescription "Installs All Games"
VIAddVersionKey FileVersion "${VERSION}"
VIAddVersionKey LegalCopyright ""
!define MUI_ICON "${FILES}\app\icons\game-launcher.ico"
!define MUI_UNICON "${FILES}\app\icons\game-launcher.ico"
; Two pages and no questions: it installs, then says that it is done, with "Open All Games now" ticked
BrandingText " "
ShowInstDetails nevershow
!define MUI_PAGE_HEADER_TEXT "Installing All Games"
!define MUI_PAGE_HEADER_SUBTEXT "This takes a minute or two. You don't have to do anything."
!insertmacro MUI_PAGE_INSTFILES
!define MUI_PAGE_CUSTOMFUNCTION_PRE NoLastPage
!define MUI_FINISHPAGE_TITLE "All Games is ready"
!define MUI_FINISHPAGE_TEXT "To open it later, double-click All Games on the desktop. If it isn't there, press the Windows key and type All Games."
!define MUI_FINISHPAGE_BUTTON "Finish"
!define MUI_FINISHPAGE_RUN "$INSTDIR\All Games.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open All Games now"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Function .onInit
    StrCpy $UPDATING 0
    ${GetParameters} $0
    ClearErrors
    ${GetOptions} $0 "/UPDATE" $1
    IfErrors +2
        StrCpy $UPDATING 1
FunctionEnd
Function NoLastPage
    StrCmp $UPDATING 1 0 +2
        Abort
FunctionEnd

Section
    StrCmp $UPDATING 1 0 +2
        SetAutoClose true
    StrCpy $2 0
    ReadRegStr $1 HKCU "${KEY}" "InstallLocation"      ; empty the first time
    ; An open copy keeps its files locked
    IfFileExists "$INSTDIR\runtime\bin\pythonw.exe" 0 free
    again:
        ClearErrors
        FileOpen $0 "$INSTDIR\runtime\bin\pythonw.exe" a
        IfErrors 0 closed
        StrCmp $UPDATING 1 0 ask      ; it is closing right now: up to half a minute for that
        IntOp $2 $2 + 1
        IntCmp $2 60 ask 0 ask
        Sleep 500
        Goto again
        ask:
        MessageBox MB_RETRYCANCEL|MB_ICONEXCLAMATION "All Games is still open. Close its window, then click Retry here." /SD IDCANCEL IDRETRY again
        Abort
    closed:
        FileClose $0
        RMDir /r "$INSTDIR\runtime"
        RMDir /r "$INSTDIR\app"
    free:
    SetOutPath "$INSTDIR"
    File /r "${FILES}\*"
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    CreateShortcut "$SMPROGRAMS\All Games.lnk" "$INSTDIR\All Games.exe"
    StrCmp $1 "" 0 +2      ; an update doesn't put it back for who deleted it
        CreateShortcut "$DESKTOP\All Games.lnk" "$INSTDIR\All Games.exe"
    CreateShortcut "$SMPROGRAMS\Game Artwork.lnk" "$INSTDIR\Game Artwork.exe"
    DetailPrint "Making a folder for each console's games"
    ExecWait '"$INSTDIR\runtime\bin\pythonw.exe" -I -X utf8 "$INSTDIR\app\bin\game-launcher" --folders'
    WriteRegStr HKCU "${KEY}" "DisplayName" "All Games"
    WriteRegStr HKCU "${KEY}" "DisplayVersion" "${VERSION}"
    WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\All Games.exe"
    WriteRegStr HKCU "${KEY}" "InstallLocation" "$INSTDIR"
    WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
    WriteRegDWORD HKCU "${KEY}" "NoModify" 1
    WriteRegDWORD HKCU "${KEY}" "NoRepair" 1
    StrCmp $UPDATING 1 0 +2
        Exec '"$INSTDIR\All Games.exe"'
SectionEnd

; Favorites and covers in $LOCALAPPDATA\All Games stay, as do all games and the ROMs folders
Section Uninstall
    RMDir /r "$INSTDIR\runtime"
    RMDir /r "$INSTDIR\app"
    Delete "$INSTDIR\All Games.exe"
    Delete "$INSTDIR\Game Artwork.exe"
    Delete "$INSTDIR\README.txt"
    Delete "$INSTDIR\Uninstall.exe"
    RMDir "$INSTDIR"
    Delete "$SMPROGRAMS\All Games.lnk"
    Delete "$DESKTOP\All Games.lnk"
    Delete "$SMPROGRAMS\Game Artwork.lnk"
    DeleteRegKey HKCU "${KEY}"
    DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "All Games"
    DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run" "All Games"
SectionEnd
