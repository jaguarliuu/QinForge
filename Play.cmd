@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
if not exist "Runtime\v1.2.0\QinForge\Windows\QinArray.exe" echo First run downloads the verified 648 MB Windows release from GitHub.
powershell.exe -NoProfile -File "%~dp0Tools\Get-QinForge.ps1" -Set Game
if errorlevel 1 goto error
call "%~dp0Runtime\v1.2.0\QinForge\Play.cmd"
set "rc=%errorlevel%"
popd
exit /b %rc%
:error
echo See README.md to install manually, or open Demo\index.html.
popd
pause
exit /b 1
