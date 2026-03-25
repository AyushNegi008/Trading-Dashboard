

@echo off
echo Starting Python multiprocessing script...
timeout /t 1 >nul

:: Run the Python script
python multi_processing_crypto.py

:: Check if the script exited successfully
if %errorlevel%==0 (
    echo Python multiprocessing script completed successfully.
) else (
    echo Python multiprocessing script encountered an error!
)
pause
