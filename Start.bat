@echo off
setlocal
pushd "%~dp0" || exit /b 1
where py >nul 2>nul
if errorlevel 1 (
    python -B breeze_theme_editor.py themes.ini
) else (
    py -3 -B breeze_theme_editor.py themes.ini
)
set "rc=%errorlevel%"
popd
if not "%rc%"=="0" pause
exit /b %rc%
