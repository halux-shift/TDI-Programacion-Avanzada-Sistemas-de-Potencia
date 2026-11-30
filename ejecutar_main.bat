@echo off
title Simulacion Sistema de Potencia
color 0B

cd /d "%~dp0"

echo ==========================================
echo       SIMULACION SISTEMA DE POTENCIA
echo ==========================================
echo.
echo Se ejecutara una red ficticia con: Semilla 17, 2000 nodos, 
echo 200 generadores,nodo de referencia = 1, voltaje de referencia = 1 p.u.
echo Potencia base de 1000.0 MVA. 
echo.
pause
echo.
echo Iniciando simulacion...
echo.

python -u main_hito3.py

if errorlevel 1 (
    echo.
    echo ERROR: La simulacion no pudo finalizar.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo       Simulacion FINALIZADA
echo ==========================================
echo.
pause