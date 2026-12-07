
"""
Benchmark de rendimiento computacional del sistema de potencia.

Evalúa el tiempo de ejecución de distintas operaciones para redes
de diferentes tamaños. Los datos generados son sintéticos y
reproducibles; no representan una red eléctrica real.
"""

import csv
import random
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import scipy
import os
import platform
import subprocess

from Red_simulada import generar_red
from main_hito3 import esperar_tecla

# ---------------------------------------------------------
# Configuración del benchmark
# ---------------------------------------------------------

TAMANOS_RED = [250, 500, 1000, 1500, 2000]
MEDICIONES = 21
SEMILLA = 17

CANTIDAD_GENERADORES_PORCENTAJE = 0.10

NODO_REFERENCIA = 1
VOLTAJE_REFERENCIA = 1.0
S_BASE = 1000.0

CARPETA_RESULTADOS = Path("resultados_benchmark")


# ---------------------------------------------------------
# Preparación de la red
# ---------------------------------------------------------

def crear_red(nodos, semilla):
    """Genera una red sintética reproducible para el benchmark."""
    cantidad_generadores = max(
        5,
        int(nodos * CANTIDAD_GENERADORES_PORCENTAJE)
    )

    return generar_red(
        cantidad_nodos=nodos,
        semilla=semilla,
        cantidad_generadores=cantidad_generadores
    )


# ---------------------------------------------------------
# Operaciones evaluadas
# ---------------------------------------------------------

def medir_adyacencia(sistema):
    """Mide la construcción de la lista de adyacencia."""
    return sistema.construir_adyacencia()


def medir_conectividad(sistema):
    """Mide la verificación de conectividad de la red."""
    return sistema.verificar_conexa(NODO_REFERENCIA)


def medir_ybus(sistema):
    """Mide la construcción de la matriz Ybus."""
    return sistema.construir_ybus()


def medir_voltajes(sistema):
    """Mide la resolución de los voltajes nodales."""
    return sistema.resolver_voltajes(
        NODO_REFERENCIA,
        VOLTAJE_REFERENCIA,
        S_BASE
    )


OPERACIONES = {
    "adyacencia": medir_adyacencia,
    "conectividad": medir_conectividad,
    "Ybus": medir_ybus,
    "voltajes": medir_voltajes,
}


# ---------------------------------------------------------
# Medición del tiempo
# ---------------------------------------------------------

def medir_tiempo(funcion, sistema):
    """Ejecuta una operación y devuelve su tiempo en segundos."""
    inicio = time.perf_counter()
    funcion(sistema)
    fin = time.perf_counter()

    return fin - inicio


def ejecutar_calentamiento():
    """Ejecuta las operaciones una vez sin registrar sus tiempos."""
    print("\nRealizando ejecuciones de calentamiento...")

    sistema = crear_red(250, SEMILLA)

    for nombre, funcion in OPERACIONES.items():
        print(f"  Calentamiento: {nombre}")
        funcion(sistema)

    print("Calentamiento finalizado.\n")


# ---------------------------------------------------------
# Ejecución del benchmark
# ---------------------------------------------------------

def ejecutar_benchmark():
    """Realiza las mediciones para todos los tamaños de red."""
    resultados = []

    ejecutar_calentamiento()

    total = len(TAMANOS_RED) * MEDICIONES
    progreso = 0

    for cantidad_nodos in TAMANOS_RED:
        print(f"\nEvaluando red de {cantidad_nodos} nodos...")

        for repeticion in range(MEDICIONES):
            semilla = SEMILLA + repeticion

            # La generación de la red queda fuera del cronómetro.
            sistema = crear_red(cantidad_nodos, semilla)

            # Se aleatoriza el orden de las operaciones para reducir
            # posibles sesgos por el orden de ejecución.
            nombres = list(OPERACIONES.keys())
            random.Random(semilla).shuffle(nombres)

            for nombre in nombres:
                funcion = OPERACIONES[nombre]

                tiempo = medir_tiempo(funcion, sistema)

                resultados.append({
                    "nodos": cantidad_nodos,
                    "repeticion": repeticion + 1,
                    "operacion": nombre,
                    "tiempo_segundos": tiempo,
                })

            progreso += 1
            porcentaje = 100 * progreso / total

            print(
                f"\rProgreso: {progreso}/{total} "
                f"({porcentaje:.1f}%)",
                end="",
                flush=True
            )

        print()

    return resultados


# ---------------------------------------------------------
# Estadísticas y exportación
# ---------------------------------------------------------

def calcular_estadisticas(resultados):
    """Calcula estadísticas descriptivas por operación y tamaño."""
    resumen = []

    for cantidad_nodos in TAMANOS_RED:
        for nombre in OPERACIONES:
            tiempos = [
                r["tiempo_segundos"]
                for r in resultados
                if r["nodos"] == cantidad_nodos
                and r["operacion"] == nombre
            ]

            resumen.append({
                "nodos": cantidad_nodos,
                "operacion": nombre,
                "promedio_s": np.mean(tiempos),
                "mediana_s": np.median(tiempos),
                "desviacion_s": np.std(tiempos, ddof=1),
                "minimo_s": np.min(tiempos),
                "maximo_s": np.max(tiempos),
            })

    return resumen

def imprimir_crecimiento(resumen):
    """
    Imprime cuánto crece cada tiempo entre el menor y el mayor tamaño.
    """
    menor, mayor = min(TAMANOS_RED), max(TAMANOS_RED)
    print(f"\nCrecimiento de {menor} a {mayor} nodos")

    for nombre in OPERACIONES:
        t = {
            r["nodos"]: r["promedio_s"]
            for r in resumen
            if r["operacion"] == nombre
        }
        factor = t[mayor] / t[menor]
        exponente = np.log(factor) / np.log(mayor / menor)
        print(
            f"{nombre}: x{factor:.2f}, exponente efectivo {exponente:.2f}"
        )

def guardar_csv(resultados, resumen):
    """Guarda las mediciones individuales y el resumen estadístico."""
    CARPETA_RESULTADOS.mkdir(exist_ok=True)

    ruta_mediciones = CARPETA_RESULTADOS / "mediciones.csv"
    ruta_resumen = CARPETA_RESULTADOS / "resumen.csv"

    with ruta_mediciones.open(
        "w", newline="", encoding="utf-8"
    ) as archivo:
        campos = [
            "nodos",
            "repeticion",
            "operacion",
            "tiempo_segundos",
        ]

        escritor = csv.DictWriter(archivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(resultados)

    with ruta_resumen.open(
        "w", newline="", encoding="utf-8"
    ) as archivo:
        campos = [
            "nodos",
            "operacion",
            "promedio_s",
            "mediana_s",
            "desviacion_s",
            "minimo_s",
            "maximo_s",
        ]

        escritor = csv.DictWriter(archivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(resumen)


# ---------------------------------------------------------
# Gráficos
# ---------------------------------------------------------

def graficar_operacion(resumen, operacion, nombre):
    """Genera el gráfico de escalabilidad de una operación."""
    datos = [
        r for r in resumen
        if r["operacion"] == operacion
    ]

    nodos = [r["nodos"] for r in datos]
    promedios = [r["promedio_s"] for r in datos]
    desviaciones = [r["desviacion_s"] for r in datos]

    figura, eje = plt.subplots(figsize=(8, 5))

    eje.errorbar(
        nodos,
        promedios,
        yerr=desviaciones,
        marker="o",
        capsize=4
    )

    eje.set_xlabel("Cantidad de nodos")
    eje.set_ylabel("Tiempo de ejecución [s]")
    eje.grid(True, alpha=0.3)

    figura.tight_layout()

    figura.savefig(
        CARPETA_RESULTADOS / f"{nombre}.png",
        dpi=300
    )
    figura.savefig(
        CARPETA_RESULTADOS / f"{nombre}.pdf"
    )

    plt.close(figura)


def graficar_resultados(resumen):
    """Genera un gráfico individual para cada operación."""
    CARPETA_RESULTADOS.mkdir(exist_ok=True)

    graficar_operacion(
        resumen, "adyacencia", "tiempo_adyacencia"
    )
    graficar_operacion(
        resumen, "conectividad", "tiempo_conectividad"
    )
    graficar_operacion(
        resumen, "Ybus", "tiempo_Ybus"
    )
    graficar_operacion(
        resumen, "voltajes", "tiempo_voltajes"
    )

    print("\nGráficos generados correctamente.")


# ---------------------------------------------------------
# Pruebas estadísticas
# ---------------------------------------------------------


def comparar_extremos(resultados):
    """
    Compara los tiempos de las redes más pequeñas y más grandes
    mediante la prueba de rangos con signo de Wilcoxon.
    Las mediciones se emparejan por número de repetición.
    """
    try:
        from scipy.stats import wilcoxon
    except ImportError:
        print(
            "\nSciPy no está instalado. "
            "Se omite la prueba estadística."
        )
        return

    menor = min(TAMANOS_RED)
    mayor = max(TAMANOS_RED)

    print(
        f"\nComparación estadística: "
        f"{menor} frente a {mayor} nodos"
    )

    for operacion in OPERACIONES:
        tiempos_menor = [
            r["tiempo_segundos"]
            for r in resultados
            if r["nodos"] == menor
            and r["operacion"] == operacion
        ]

        tiempos_mayor = [
            r["tiempo_segundos"]
            for r in resultados
            if r["nodos"] == mayor
            and r["operacion"] == operacion
        ]

        prueba = wilcoxon(
            tiempos_menor,
            tiempos_mayor,
            alternative="two-sided"
        )

        print(
            f"{operacion}: p-value = {prueba.pvalue:.6g}"
        )

        print(
            f"{operacion}: W = {prueba.statistic:.0f}, "
            f"p-value = {prueba.pvalue:.6g}"
        )

# ---------------------------------------------------------
# Datos del equipo que ejecuta el código
# ---------------------------------------------------------
def obtener_cpu_y_ram():
    sistema = platform.system()
    cpu = platform.processor() or "Desconocido"
    ram_gb = "Desconocida"

    try:
        if sistema == "Windows":
            # Modelo de CPU
            cmd_cpu = 'powershell -Command "(Get-CimInstance Win32_Processor).Name"'
            res_cpu = subprocess.check_output(cmd_cpu, shell=True, text=True).strip()
            if res_cpu:
                cpu = res_cpu

            # Memoria RAM total en GB
            cmd_ram = 'powershell -Command "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory"'
            res_ram = subprocess.check_output(cmd_ram, shell=True, text=True).strip()
            if res_ram.isdigit():
                ram_gb = f"{int(res_ram) / (1024**3):.1f} GB"

        elif sistema == "Linux":
            # Modelo de CPU desde /proc/cpuinfo
            with open("/proc/cpuinfo", "r", encoding="utf-8") as f:
                for linea in f:
                    if "model name" in linea:
                        cpu = linea.split(":", 1)[1].strip()
                        break

            # Memoria RAM total desde /proc/meminfo
            with open("/proc/meminfo", "r", encoding="utf-8") as f:
                for linea in f:
                    if "MemTotal" in linea:
                        kb = int(linea.split()[1])
                        ram_gb = f"{kb / (1024**2):.1f} GB"
                        break

        elif sistema == "Darwin":  # macOS
            res_cpu = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True).strip()
            if res_cpu:
                cpu = res_cpu

            res_ram = subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True).strip()
            if res_ram.isdigit():
                ram_gb = f"{int(res_ram) / (1024**3):.1f} GB"

    except Exception:
        pass  # Si falla algún comando del sistema, mantiene los valores por defecto

    return cpu, ram_gb

def imprimir_equipo():
    cpu, ram = obtener_cpu_y_ram()
    print("======================================")
    print("INFORMACIÓN DEL EQUIPO")
    print("======================================")
    print(f"Sistema Operativo : {platform.system()} {platform.release()} ({platform.machine()})")
    print(f"Procesador        : {cpu}")
    print(f"Memoria RAM       : {ram}")
    print(f"Hilos lógicos     : {os.cpu_count()}")
    print(f"Python            : {platform.python_version()}")
    print(f"NumPy             : {np.__version__}")
    print(f"SciPy             : {scipy.__version__}")
    print("==============================\n")

# ---------------------------------------------------------
# Programa principal
# ---------------------------------------------------------

def main():
    """Ejecuta el benchmark y genera sus resultados."""
    imprimir_equipo()
    esperar_tecla()
    print(f"Tamaños de red: {TAMANOS_RED}")
    print(f"Mediciones por tamaño: {MEDICIONES}")
    print(f"Semilla base: {SEMILLA}")
    
    resultados = ejecutar_benchmark()
    resumen = calcular_estadisticas(resultados)
    print()
    print("-------------------------------------------------")
    print("Factores de crecimiento y exponentes efectivos")
    print("-------------------------------------------------")
    imprimir_crecimiento(resumen)

    guardar_csv(resultados, resumen)
    esperar_tecla()
    graficar_resultados(resumen)
    comparar_extremos(resultados)

    print("\n========================================")
    print(" BENCHMARK FINALIZADO")
    print("========================================")
    print(f"Resultados guardados en: {CARPETA_RESULTADOS}")


if __name__ == "__main__":
    main()
