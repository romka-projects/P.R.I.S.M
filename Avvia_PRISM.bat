@echo off
title Avvio PRISM
setlocal

:: Spostati nella cartella dello script
cd /d "%~dp0"

:: Prova ad avviare con pythonw (nessuna finestra di terminale)
where pythonw >nul 2>nul
if %errorlevel% equ 0 (
    start "" pythonw main.py
    exit /b
)

:: Prova ad avviare con pyw
where pyw >nul 2>nul
if %errorlevel% equ 0 (
    start "" pyw main.py
    exit /b
)

:: Fallback su python standard se pythonw non e' disponibile
where python >nul 2>nul
if %errorlevel% equ 0 (
    start "" python main.py
    exit /b
)

:: Fallback su py standard
where py >nul 2>nul
if %errorlevel% equ 0 (
    start "" py main.py
    exit /b
)

echo.
echo ====================================================
echo  ERRORE: Python non e' stato trovato nel sistema!
echo ====================================================
echo  Assicurati che Python sia installato e nel PATH.
echo.
pause
