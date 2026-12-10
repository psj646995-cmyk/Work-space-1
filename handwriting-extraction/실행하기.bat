@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo ============================================
echo  [B] Handwriting extraction
echo  Please keep this window open until it finishes.
echo ============================================
echo.
echo [Step 1] Looking for Python...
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
echo [Step 2] Checking Git ^(needed by Claude Code^)...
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

:done
echo.
echo ============================================
echo  Finished or stopped.
echo  Open the output folder and check results.html
echo  Press any key to close this window.
echo ============================================
pause >nul
