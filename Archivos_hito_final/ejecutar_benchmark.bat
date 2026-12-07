@echo off
title Benchmark - Sistema de Potencia
color 0B

cd /d "%~dp0"

echo ==========================================
echo       BENCHMARK - SISTEMA DE POTENCIA
echo ==========================================
echo.
echo Se evaluaran redes de 250 a 2000 nodos.
echo Se realizaran 21 mediciones por tamano.
echo.
echo Iniciando benchmark...
echo.

python -u benchmark_hito3.py

if errorlevel 1 (
    echo.
    echo ERROR: El benchmark no pudo finalizar.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo       BENCHMARK FINALIZADO
echo ==========================================
echo.
echo Abriendo resultados...

start "" "%~dp0resultados_benchmark\tiempo_adyacencia.png"
start "" "%~dp0resultados_benchmark\tiempo_conectividad.png"
start "" "%~dp0resultados_benchmark\tiempo_Ybus.png"
start "" "%~dp0resultados_benchmark\tiempo_voltajes.png"
start "" "%~dp0resultados_benchmark\resumen.csv"

echo.
echo Graficos y resultados abiertos correctamente.
echo.
pause
