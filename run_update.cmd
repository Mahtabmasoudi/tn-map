@echo off
echo ============================================================
echo  DISABLED - do not run.
echo.
echo  land_values_update.py used ATTOM's property/snapshot SEARCH
echo  endpoint, which your plan does NOT support. It spent API calls
echo  with no result. It is turned off so it cannot waste more quota.
echo.
echo  To collect ATTOM data, use your WORKING fetcher instead:
echo     cd C:\Users\mahta\Downloads\tnparcels\_build
echo     python attom_fetch.py YOUR_KEY
echo ============================================================
pause
