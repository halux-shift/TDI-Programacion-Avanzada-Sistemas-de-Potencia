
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

from Red_simulada import generar_red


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



# ---------------------------------------------------------
# Programa principal
# ---------------------------------------------------------

def main():
    """Ejecuta el benchmark y genera sus resultados."""
    print("========================================")
    print(" BENCHMARK - SISTEMA DE POTENCIA")
    print("========================================")
    print(f"Tamaños de red: {TAMANOS_RED}")
    print(f"Mediciones por tamaño: {MEDICIONES}")
    print(f"Semilla base: {SEMILLA}")

    resultados = ejecutar_benchmark()
    resumen = calcular_estadisticas(resultados)

    guardar_csv(resultados, resumen)
    graficar_resultados(resumen)
    comparar_extremos(resultados)

    print("\n========================================")
    print(" BENCHMARK FINALIZADO")
    print("========================================")
    print(f"Resultados guardados en: {CARPETA_RESULTADOS}")


if __name__ == "__main__":
    main()
