#!/bin/bash
# Ejecuta el benchmark del sistema de potencia (equivalente a ejecutar_benchmark.bat)

cd "$(dirname "$0")" || exit 1

printf '\033]0;Benchmark - Sistema de Potencia\007'
CIAN='\033[96m'
NORMAL='\033[0m'

pausa() {
    read -n 1 -s -r -p "Presiona cualquier tecla para continuar..."
    echo
}

if ! command -v python3 >/dev/null 2>&1; then
    echo "No se encontró Python 3. Instálalo desde python.org."
    pausa
    exit 1
fi

echo -e "${CIAN}=========================================="
echo "      BENCHMARK - SISTEMA DE POTENCIA"
echo "=========================================="
echo
echo "Se evaluarán redes de 250 a 2000 nodos."
echo "Se realizarán 21 mediciones por tamaño."
echo -e "${NORMAL}"
echo "Iniciando benchmark..."
echo

if ! python3 -u benchmark_hito3.py; then
    echo
    echo "ERROR: El benchmark no pudo finalizar."
    pausa
    exit 1
fi

echo
echo -e "${CIAN}=========================================="
echo "      BENCHMARK FINALIZADO"
echo "==========================================${NORMAL}"
echo
echo "Abriendo resultados..."

open "resultados_benchmark/tiempo_adyacencia.png"
open "resultados_benchmark/tiempo_conectividad.png"
open "resultados_benchmark/tiempo_Ybus.png"
open "resultados_benchmark/tiempo_voltajes.png"
open "resultados_benchmark/resumen.csv"

echo
echo "Gráficos y resultados abiertos correctamente."
echo
pausa
