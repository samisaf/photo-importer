@echo off
:: Change the current directory to the location of this batch file
cd /d "%~dp0"

echo Starting Photo Import...
echo ---------------------------------

:: Run the python script
python photo_importer.py

echo.
echo ---------------------------------
echo Script finished.
pause