@echo off
title Inspire Rentals - Executive Demo Launcher
echo ====================================================
echo  INSPIRE RENTALS: STOCK OPTIMIZATION DASHBOARD
echo ====================================================
echo.
echo [1/3] Syncing latest Excel data to Dashboard...
python Refresh_Dashboard_Data.py
echo.

echo [2/3] Starting Lease Intelligence Bridge...
start "Lease Bridge Server" python lease_bridge.py
timeout /t 2 /nobreak > nul

echo [3/3] Launching Executive Presentation...
start "" "Inspire_Rentals_Presentation.html"

echo.
echo ====================================================
echo  DASHBOARD IS NOW ACTIVE
echo  Keep the Bridge window open for PDF intelligence.
echo ====================================================
pause
