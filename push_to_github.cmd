@echo off
setlocal
cd /d "%~dp0"
echo ============================================================
echo  Pushing land_values  ->  github.com/Mahtabmasoudi/tn-map
echo ============================================================
echo.
if exist ".git" (
  echo Removing the partial repo left by the bridge...
  attrib -r -h -s ".git" /s /d >nul 2>&1
  rmdir /s /q ".git"
)
git init
git config user.email "mahtabmasoudinezhad@gmail.com"
git config user.name  "Mahtab Masoudi Nezhad"
git add .
git commit -m "Land Values (TN): ATTOM + assessment map, 4 analyses, midsize assessment data"
git branch -M main
git remote add origin https://github.com/Mahtabmasoudi/tn-map.git
echo.
echo Checking that your API key is NOT being pushed...
git ls-files | findstr /x "attom_api_key.txt" >nul && (echo   WARNING: key is staged - stopping & pause & exit /b 1) || echo   OK: attom_api_key.txt is excluded.
echo.
echo Pushing... (a GitHub sign-in window may appear the first time)
git push -u origin main
echo.
echo ------------------------------------------------------------
echo  If "repository not found": create an EMPTY repo named tn-map
echo    under the Mahtabmasoudi account on github.com, then re-run.
echo  If "rejected / non-fast-forward": the repo already has content.
echo    To overwrite it, run:  git push -u origin main --force
echo ------------------------------------------------------------
echo.
pause
endlocal
