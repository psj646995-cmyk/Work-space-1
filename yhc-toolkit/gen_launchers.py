"""Generate the ASCII-only Windows launchers (실행하기.bat) for tools A, B and C.

They share one Python finder that also installs Python when it is missing.
Run from the repo root:  python3 yhc-toolkit/gen_launchers.py
"""
import re, sys
from pathlib import Path

FINDER = r'''echo [Step 1] Looking for Python...
call :findpy
if defined PY goto :havepy
echo.
echo     Python is not installed. Installing it automatically now...
echo     This takes 1-3 minutes. If Windows asks for permission, click Yes.
echo.
call :installpy
echo.
echo     Checking again...
call :findpy
if defined PY goto :havepy
echo.
echo [ERROR] Python could not be installed automatically.
echo.
echo  Please install it by hand:
echo   1. Go to https://www.python.org/downloads/ and install Python.
echo   2. On the FIRST install screen, check the box
echo      "Add python.exe to PATH" before clicking Install.
echo   3. Close this window and double-click this file again.
echo.
echo  If Python is already installed and you still see this:
echo   Windows Settings - Apps - Advanced app settings -
echo   App execution aliases - turn OFF "python.exe" and "python3.exe".
goto :done

:findpy
rem Each candidate is actually RUN. The fake "python" shortcut from the
rem Microsoft Store (it only prints "Python" and does nothing) is skipped.
call :trycmd "py -3"
call :trycmd "python"
call :trycmd "python3"
for /d %%D in ("%LocalAppData%\Programs\Python\Python3*" "%ProgramFiles%\Python3*" "%ProgramFiles(x86)%\Python3*" "%SystemDrive%\Python3*" "%UserProfile%\anaconda3" "%UserProfile%\miniconda3" "%LocalAppData%\anaconda3" "%ProgramData%\anaconda3" "%ProgramData%\miniconda3") do (
    if exist "%%~D\python.exe" call :tryexe "%%~D\python.exe"
)
goto :eof

:installpy
where winget >nul 2>nul
if errorlevel 1 goto :installpy_direct
echo     Installing with winget ^(Windows package manager^)...
winget install -e --id Python.Python.3.12 --scope user --silent --accept-package-agreements --accept-source-agreements
if exist "%LocalAppData%\Programs\Python\Python312\python.exe" goto :eof
echo     winget did not work. Trying a direct download instead...
:installpy_direct
set "PYINST=%TEMP%\python-3.12.10-amd64.exe"
echo     Downloading Python 3.12 from python.org...
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol='Tls12'; Invoke-WebRequest -UseBasicParsing -Uri 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -OutFile (Join-Path $env:TEMP 'python-3.12.10-amd64.exe')"
if not exist "%PYINST%" goto :installpy_fail
echo     Installing Python 3.12...
"%PYINST%" /quiet InstallAllUsers=0 PrependPath=1 Include_launcher=1 Include_test=0
del "%PYINST%" >nul 2>nul
goto :eof
:installpy_fail
echo     [ERROR] Download failed. Check the internet connection.
goto :eof

:trycmd
if defined PY goto :eof
set "OUT="
for /f "delims=" %%L in ('%~1 -c "print(4242+1)" 2^>nul') do set "OUT=%%L"
if not "!OUT!"=="4243" goto :trycmd_no
set "PY=%~1"
echo     %~1 ... OK
goto :eof
:trycmd_no
echo     %~1 ... not usable
goto :eof

:tryexe
if defined PY goto :eof
set "OUT="
for /f "delims=" %%L in ('call "%~1" -c "print(4242+1)" 2^>nul') do set "OUT=%%L"
if not "!OUT!"=="4243" goto :tryexe_no
set "PY="%~1""
echo     %~1 ... OK
goto :eof
:tryexe_no
echo     %~1 ... not usable
goto :eof

:havepy
for /f "delims=" %%V in ('call !PY! --version 2^>^&1') do echo     Using: %%V
echo.
'''

HEAD = '''@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo ============================================
{banner}
echo ============================================
echo.
'''

TAIL = '''
:done
echo.
echo ============================================
{tail}
echo  Press any key to close this window.
echo ============================================
pause >nul
'''

def build(banner, body, tail):
    s = HEAD.format(banner=banner) + FINDER + body + TAIL.format(tail=tail)
    assert all(ord(c) < 128 for c in s), "launcher must be ASCII"
    return s.replace("\r\n", "\n").replace("\n", "\r\n").encode("ascii")

A_BODY = r'''echo [Step 2] Checking required packages ^(first run may take a few minutes^)...
!PY! -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Could not install the required packages.
    echo  See the pip messages above for the reason.
    echo  Common cause: no internet connection.
    goto :done
)
echo.
echo [Step 3] Making the Christmas cards...
echo.
!PY! -X utf8 compose.py
if errorlevel 1 echo [ERROR] The program stopped with an error. See the messages above.
'''

B_BODY = r'''echo [Step 2] Checking Git ^(needed by Claude Code^)...
set "PATH=%UserProfile%\.local\bin;%ProgramFiles%\Git\cmd;%LocalAppData%\Programs\Git\cmd;%PATH%"
where git >nul 2>nul
if not errorlevel 1 goto :havegit
echo     git ... missing, installing it now. If Windows asks for permission, click Yes.
where winget >nul 2>nul
if errorlevel 1 goto :nogit
winget install -e --id Git.Git --silent --accept-package-agreements --accept-source-agreements
where git >nul 2>nul
if not errorlevel 1 goto :havegit
:nogit
echo.
echo [ERROR] Git could not be installed automatically.
echo  Install it from https://git-scm.com/download/win ^(just click Next^),
echo  then double-click this file again.
goto :done
:havegit
echo     git ... OK
echo.

echo [Step 3] Checking the Claude Code program...
where claude >nul 2>nul
if not errorlevel 1 goto :haveclaude
echo     claude ... missing, installing Claude Code now...
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://claude.ai/install.ps1 | iex"
where claude >nul 2>nul
if not errorlevel 1 goto :claudelogin
echo.
echo [ERROR] Claude Code could not be installed automatically.
echo  See the messages above. Common cause: no internet connection.
echo  Manual install: open PowerShell and run
echo      irm https://claude.ai/install.ps1 ^| iex
goto :done

:claudelogin
echo.
echo ============================================
echo  Claude Code was installed. You need to LOG IN once.
echo  After you press a key, a Claude screen opens in this window:
echo    1. Follow the steps and log in with a PAID Claude account
echo       ^(Pro or higher^). A browser may open for the login.
echo    2. When login is done and you see the Claude prompt,
echo       type  /exit  and press Enter.
echo  The handwriting tool then starts automatically.
echo ============================================
pause
call claude
echo.
:haveclaude
echo     claude ... OK
echo.
echo [Step 4] Reading the handwriting...
echo  Please keep this window OPEN.
echo  If it hits a usage limit, it will wait and retry automatically.
echo.
!PY! -X utf8 extract.py
if errorlevel 1 echo [ERROR] The program stopped with an error. See the messages above.
'''

C_BODY = r'''echo [Step 2] Checking required packages...
!PY! -c "import PIL" >nul 2>nul
if errorlevel 1 (
    echo     Pillow ... missing, installing now. Please wait...
    !PY! -m pip install --disable-pip-version-check pillow
    !PY! -c "import PIL" >nul 2>nul
    if errorlevel 1 (
        echo.
        echo [ERROR] Could not install Pillow ^(the image library^).
        echo  See the pip messages above for the reason.
        echo  Common cause: no internet connection.
        goto :done
    )
)
echo     Pillow ... OK
!PY! -c "import pillow_heif" >nul 2>nul
if errorlevel 1 (
    echo     pillow-heif ^(iPhone HEIC photos^) ... missing, installing now...
    !PY! -m pip install --disable-pip-version-check pillow-heif
    !PY! -c "import pillow_heif" >nul 2>nul
    if errorlevel 1 (
        echo     [WARNING] pillow-heif could not be installed.
        echo     Only HEIC photos will be skipped. Everything else works.
    ) else (
        echo     pillow-heif ... OK
    )
) else (
    echo     pillow-heif ... OK
)
echo.
echo [Step 3] Processing photos...
echo.
!PY! -X utf8 resize.py
if errorlevel 1 echo [ERROR] The resizer stopped with an error. See the messages above.
'''

P_BODY = r'''echo [Step 2] Checking required packages ^(first run may take a few minutes^)...
!PY! -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Could not install the required packages.
    echo  See the pip messages above for the reason.
    echo  Common cause: no internet connection.
    goto :done
)
echo.
echo [Step 3] Making the prayer letter...
echo.
!PY! -X utf8 make_letter.py
if errorlevel 1 echo [ERROR] Some letters could not be made. See the messages above.
'''

out = {
 "christmas-letter": build("echo  [A] Christmas card maker\necho  Please keep this window open until it finishes.", A_BODY,
                           "echo  Finished or stopped. Check the output folder.\necho  Problems are listed in output\\mismatch_report.html"),
 "handwriting-extraction": build("echo  [B] Handwriting extraction\necho  Please keep this window open until it finishes.", B_BODY,
                           "echo  Finished or stopped.\necho  Open the output folder and check results.html"),
 "photo-resizer": build("echo  [C] Photo resizer: shrink photos over 5MB\necho  input  folder : put your photos here\necho  output folder : results appear here", C_BODY,
                           "echo  Done. Check the output folder.\necho  A full record is saved in log.txt"),
}
out["prayer-letter"] = build("echo  [B] Prayer letter designer\necho  Put your Word/HWP letter in the input folder.", P_BODY,
                             "echo  Finished. Check the output folder.\necho  A full record is saved in log.txt")
for d, data in out.items():
    (Path(d) / "실행하기.bat").write_bytes(data)
    print(d, len(data))
