@echo off
rem Kibbly AI: one menu to set up and run the camera tests, on any Windows PC.
rem Double click this file. The first run on a new PC installs everything:
rem it needs good internet (about 2 GB, 10 to 30 minutes), so do it before the presentation day.
setlocal
cd /d "%~dp0"
title Kibbly AI

rem Where data and models live: Zaineb's laptop keeps them on D:, any other PC in the "local" folder here.
if exist "D:\kibbly_data\galleries\demo\gallery.json" (
    set "KIBBLY_DATA_ROOT=D:\kibbly_data"
    if not defined HF_HOME set "HF_HOME=D:\ai_cache\huggingface"
    if not defined YOLO_CONFIG_DIR set "YOLO_CONFIG_DIR=D:\ai_cache\ultralytics"
) else (
    set "KIBBLY_DATA_ROOT=%~dp0local\data"
    set "HF_HOME=%~dp0local\models\huggingface"
    set "YOLO_CONFIG_DIR=%~dp0local\models\ultralytics"
    set "KIBBLY_YOLO_WEIGHTS=%~dp0local\models\yolo11n.pt"
)
set "KIBBLY_GALLERY_DIR=%KIBBLY_DATA_ROOT%\galleries\demo"
set "PY=%~dp0.venv\Scripts\python.exe"
set "CAMERA_FILE=%~dp0local\camera_ip.txt"
if not exist "%~dp0local" mkdir "%~dp0local"

if not exist "%PY%" (
    call :setup
    if errorlevel 1 goto end
)
call :demo_dogs

:menu
echo.
echo  ==================== KIBBLY AI ====================
set "CAM="
if exist "%CAMERA_FILE%" set /p CAM=<"%CAMERA_FILE%"
if defined CAM echo   Camera: %CAM%
if not defined CAM echo   Camera: not found yet, choose 2
echo.
echo   1  Start the AI server and open the dashboard
echo   2  Find the camera on the WiFi
echo   3  Camera check: 3 photos and what the AI sees
echo   4  Record a dog
echo   5  Live test: serve, block or unknown dog
echo   6  List the recorded dogs
echo   7  Set up or repair: install and download the models
echo   8  Feeder check: what the STM32 would get, in the browser
echo   0  Quit
echo.
set "CHOICE="
set /p CHOICE= Choose a number and press Enter:
if "%CHOICE%"=="1" goto server
if "%CHOICE%"=="2" goto find
if "%CHOICE%"=="3" goto check
if "%CHOICE%"=="4" goto enroll
if "%CHOICE%"=="5" goto live
if "%CHOICE%"=="6" goto list
if "%CHOICE%"=="7" goto repair
if "%CHOICE%"=="8" goto feeder
if "%CHOICE%"=="0" goto end
goto menu

:server
echo Starting the AI server in its own window. Keep that window open; close it to stop the server.
start "Kibbly AI server" cmd /k ""%PY%" -m uvicorn kibbly_ai.api.app:app --host 0.0.0.0 --port 8000"
"%PY%" tools\warm_up.py
if defined CAM "%PY%" tools\find_camera.py --camera %CAM% --save "%CAMERA_FILE%" --register
start "" "http://localhost:8000/docs"
goto menu

:find
"%PY%" tools\find_camera.py --save "%CAMERA_FILE%" --register
goto menu

:feeder
call :need_camera
if errorlevel 1 goto menu
set "MEAL=biscuit"
set /p MEAL= Whose meal is it? Press Enter for biscuit: 
echo Opening the camera check in the browser: refresh the page for a new check.
start "" "http://%CAM%/check?meal=%MEAL%"
goto menu

:check
call :need_camera
if errorlevel 1 goto menu
"%PY%" tools\camera_check.py --ip %CAM%
goto menu

:enroll
call :need_camera
if errorlevel 1 goto menu
set "DOG="
set /p DOG= Dog id in small letters, for example biscuit:
if not defined DOG goto menu
echo.
echo Hold the photo 10 to 15 cm from the camera: full brightness, phone tilted so no light reflects.
echo It takes 15 photos in 10 seconds: move the photo a little the whole time.
pause
"%PY%" tools\enroll.py --dog %DOG% --camera %CAM% --count 15
echo.
echo If the AI server window is open, close it and choose 1 again so the server knows this dog.
goto menu

:live
call :need_camera
if errorlevel 1 goto menu
set "MEAL=biscuit"
set /p MEAL= Whose meal is it? Press Enter for biscuit:
set "PLAN=biscuit:4,mochi:4,unknown:4"
set /p PLAN= Test plan? Press Enter for biscuit:4,mochi:4,unknown:4 :
echo.
echo The test tells you which dog to show and waits for Enter before each group.
"%PY%" tools\live_test.py --ip %CAM% --meal-dog %MEAL% --plan %PLAN%
goto menu

:list
"%PY%" tools\enroll.py --list
goto menu

:repair
call :setup
call :demo_dogs
goto menu

:need_camera
if defined CAM (
    "%PY%" -c "import urllib.request; urllib.request.urlopen('http://%CAM%/status', timeout=3)" >nul 2>&1
    if not errorlevel 1 exit /b 0
    echo The camera is not answering at %CAM%. Looking for it again...
)
"%PY%" tools\find_camera.py --save "%CAMERA_FILE%" --register
if errorlevel 1 exit /b 1
set /p CAM=<"%CAMERA_FILE%"
exit /b 0

:demo_dogs
if exist "%KIBBLY_GALLERY_DIR%\gallery.json" exit /b 0
if not exist "%KIBBLY_GALLERY_DIR%" mkdir "%KIBBLY_GALLERY_DIR%"
copy /y "%~dp0demo_gallery\*" "%KIBBLY_GALLERY_DIR%\" >nul
echo Added the demo dogs Biscuit and Mochi.
exit /b 0

:setup
echo.
echo Setting up Kibbly AI on this PC. Needs good internet: about 2 GB, 10 to 30 minutes.
set "BASEPY="
for %%V in (3.11 3.12 3.13) do (
    if not defined BASEPY py -%%V --version >nul 2>&1 && set "BASEPY=py -%%V"
)
if not defined BASEPY (
    python -c "import sys; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 13) else 1)" >nul 2>&1 && set "BASEPY=python"
)
if not defined BASEPY (
    echo.
    echo Python 3.11 is missing. Install it from https://www.python.org/downloads/release/python-3119/
    echo and tick "Add python.exe to PATH", then double click this file again.
    pause
    exit /b 1
)
if not exist "%PY%" (
    echo Creating the Python environment with %BASEPY%...
    %BASEPY% -m venv "%~dp0.venv"
)
if not exist "%PY%" (
    echo Could not create the Python environment.
    pause
    exit /b 1
)
"%PY%" -m pip install --upgrade pip
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 (
    echo Install failed. Check the internet, then choose 7 to try again.
    pause
    exit /b 1
)
"%PY%" tools\prepare_models.py
if errorlevel 1 (
    echo Model download failed. Check the internet, then choose 7 to try again.
    pause
    exit /b 1
)
echo Setup done.
exit /b 0

:end
endlocal
