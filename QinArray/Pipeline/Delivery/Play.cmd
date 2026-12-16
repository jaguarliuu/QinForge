@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
if not exist "Windows\QinArray.exe" goto missing
if not exist "User\Qin" mkdir "User\Qin"
if not exist "User\Qin" goto readonly
start "" "%~dp0Windows\QinArray.exe" -UserDir="%~dp0User" -QinStorage="%~dp0User\Qin" -QinCap=60
set "exitcode=%errorlevel%"
popd
exit /b %exitcode%
:missing
echo Missing Windows\QinArray.exe. Extract the entire TianShu folder first.
goto trouble
:readonly
echo Cannot create the User folder. Move TianShu to a writable location.
:trouble
popd
pause
exit /b 1
