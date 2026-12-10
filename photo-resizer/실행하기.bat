@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo ============================================
echo  [C] Photo resizer: shrink photos over 5MB
echo  input  folder : put your photos here
echo  output folder : results appear here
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
echo [Step 2] Checking required packages...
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

:done
echo.
echo ============================================
echo  Done. Check the output folder.
echo  A full record is saved in log.txt
echo  Press any key to close this window.
echo ============================================
pause >nul
