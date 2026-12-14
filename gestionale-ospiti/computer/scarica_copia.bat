@echo off
rem Scarica sul computer l'ultima copia di sicurezza creata sul server.
rem Modifica la riga SERVER con il tuo utente SSH e l'indirizzo del VPS.
set SERVER=utente@indirizzo-del-vps
set CARTELLA_SERVER=/var/lib/gestionale-ospiti/copie
set DESTINAZIONE=%USERPROFILE%\Documents\Copie gestionale ospiti

if not exist "%DESTINAZIONE%" mkdir "%DESTINAZIONE%"
for /f "delims=" %%F in ('ssh %SERVER% "ls -1t %CARTELLA_SERVER%/copia_*.zip | head -n 1"') do set ULTIMA=%%F
if "%ULTIMA%"=="" (echo Nessuna copia trovata sul server. & pause & exit /b 1)
scp "%SERVER%:%ULTIMA%" "%DESTINAZIONE%\"
echo Copia salvata in "%DESTINAZIONE%"
pause
