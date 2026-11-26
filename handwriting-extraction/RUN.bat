@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ============================================
echo  Starting handwriting extraction...
echo  Please keep this window OPEN.
echo  If it hits a usage limit, it will wait
echo  and retry automatically. Do not close it.
echo ============================================
echo.

rem Prefer the "py" launcher: it only exists on a real python.org install.
rem Plain "python" can resolve to a useless Windows Store stub that does
rem nothing but print "Python" and exit, even when real Python exists too.
where py >nul 2>nul
if %ERRORLEVEL%==0 (
    py -3 -X utf8 extract.py
    goto :done
)

where python >nul 2>nul
if %ERRORLEVEL%==0 (
    python -X utf8 extract.py
    goto :done
)

echo Python was not found on this computer.
echo Please install it from https://python.org
echo (check "Add python.exe to PATH" during setup),
echo then double-click this file again.

:done
echo.
echo ============================================
echo  Finished or stopped.
echo  Open the output folder and check results.html
echo  Press any key to close this window.
echo ============================================
pause >nul
