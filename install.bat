@echo off
chcp 65001 >nul
set "ZDIR=%~1"
echo 选择插件语言 / Choose the plugin language:
echo   1 = 中文    2 = English
choice /c 12 /n /t 20 /d 1 /m "1 / 2 : "
if errorlevel 2 (set "BML=en") else (set "BML=zh")
if defined ZDIR (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" %BML% "%ZDIR%"
) else (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" %BML%
)
echo.
pause
