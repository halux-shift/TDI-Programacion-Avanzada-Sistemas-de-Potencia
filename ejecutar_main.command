#!/bin/bash
# Ejecuta la simulación del sistema de potencia (equivalente a ejecutar_main.bat)

cd "$(dirname "$0")" || exit 1

printf '\033]0;Simulación Sistema de Potencia\007'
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
echo "      SIMULACIÓN SISTEMA DE POTENCIA"
echo "=========================================="
echo
echo "Se ejecutará una red ficticia con: Semilla 17, 2000 nodos,"
echo "200 generadores, nodo de referencia = 1, voltaje de referencia = 1 p.u."
echo "Potencia base de 1000.0 MVA."
echo -e "${NORMAL}"
pausa
echo
echo "Iniciando simulación..."
echo

if ! python3 -u main_hito3.py; then
    echo
    echo "ERROR: La simulación no pudo finalizar."
    pausa
    exit 1
fi

echo
echo -e "${CIAN}=========================================="
echo "      SIMULACIÓN FINALIZADA"
echo "==========================================${NORMAL}"
echo
pausa
