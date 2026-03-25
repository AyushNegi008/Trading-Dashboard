@echo off
echo Starting Streamlit application...
timeout /t 1 >nul

:: Run Streamlit
streamlit run ui.py

:: Check if Streamlit exited successfully
if %errorlevel%==0 (
    echo Streamlit application closed successfully.
) else (
    echo Streamlit application encountered an error!
)
pause
