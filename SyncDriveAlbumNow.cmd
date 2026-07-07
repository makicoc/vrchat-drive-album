@echo off
cd /d "%~dp0"
echo Starting Google Drive album sync...
git commit --allow-empty -m "Sync Drive album now"
if errorlevel 1 goto error
git push
if errorlevel 1 goto error
echo.
echo Sync requested. GitHub Pages will update in about 30-60 seconds.
echo After that, press the refresh icon in the VRChat album.
pause
exit /b 0
:error
echo.
echo Sync request failed. Check your GitHub login and network connection.
pause
exit /b 1
