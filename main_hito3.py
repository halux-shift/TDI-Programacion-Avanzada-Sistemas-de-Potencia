"""
Módulo principal de simulación de un sistema de potencia.

Genera una red sintética y ejecuta el despacho económico, la
resolución de voltajes nodales y el cálculo de flujos por línea.
Además, presenta indicadores del sistema y genera gráficos de
los resultados en formatos PDF y PNG.
"""
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

from Red_simulada import generar_red

# ============================================================
# CONFIGURACIÓN DE LA SIMULACIÓN
# ============================================================

SEMILLA = 17
CANTIDAD_NODOS = 2000
CANTIDAD_GENERADORES = 200

NODO_REFERENCIA = 1
VOLTAJE_REFERENCIA_PU = 1.0
POTENCIA_BASE_MVA = 1000.0

CANTIDAD_LINEAS_GRAFICO = 20

CARPETA_RESULTADOS = Path("resultados_main")
CARPETA_RESULTADOS.mkdir(parents=True, exist_ok=True)
# ============================================================
# FUNCIONES AUXILIARES PARA LOS GRÁFICOS
# ============================================================

def guardar_grafico(figura, nombre_archivo, caption):
    """
    Guarda un gráfico en formatos PDF y PNG.

    El gráfico no utiliza un título superior. En su lugar, incorpora
    una descripción en la parte inferior de la figura (caption).

    Args:
        figura: Figura de Matplotlib que se desea guardar.
        nombre_archivo: Nombre base de los archivos de salida,
            sin extensión.
        caption: Descripción que se incorpora bajo el gráfico.
    """
    figura.text(
        0.5,
        0.015,
        caption,
        ha="center",
        va="bottom",
        fontsize=9
    )

    figura.tight_layout(rect=[0, 0.07, 1, 1])

    figura.savefig(
        CARPETA_RESULTADOS / f"{nombre_archivo}.pdf",
        bbox_inches="tight"
    )

    figura.savefig(
        CARPETA_RESULTADOS / f"{nombre_archivo}.png",
        dpi=300,
        bbox_inches="tight"
    )

def esperar_tecla(
        mensaje="Presiona cualquier tecla para continuar..."
    ):
    """
    Pausa la ejecución hasta que el usuario presione una tecla.

    Usa msvcrt en Windows y termios/tty en Mac y Linux.
    Si la entrada no es un terminal interactivo (por ejemplo,
    al redirigir la salida), no se detiene.
    """
    import sys

    print(f"\n{mensaje}", end="", flush=True)

    try:
        import msvcrt
        msvcrt.getch()
    except ImportError:
        if not sys.stdin.isatty():
            return

        import termios
        import tty

        descriptor = sys.stdin.fileno()
        configuracion_original = termios.tcgetattr(descriptor)

        try:
            tty.setraw(descriptor)
            sys.stdin.read(1)
        finally:
            termios.tcsetattr(
                descriptor, termios.TCSADRAIN, configuracion_original
            )

    print()

# ============================================================
# 1. DESPACHO ECONÓMICO Y ORDEN DE MÉRITO
# ============================================================

def graficar_despacho(topologia, despacho):
    """
    Grafica la potencia despachada de los generadores.

    Los generadores se ordenan de menor a mayor costo operativo.
    El gráfico compara la potencia despachada con los límites
    mínimos y máximos de generación de cada unidad.

    Args:
        topologia: Diccionario con la información de la red,
            incluyendo los parámetros de los generadores.
        despacho: Diccionario con los resultados del despacho
            económico.
    """
    generadores = topologia["generadores"]

    despacho_por_id = {
        elemento["generador_id"]: elemento["potencia_despachada"]
        for elemento in despacho["generadores_despachados"]
    }

    datos = sorted(
        generadores.items(),
        key=lambda elemento: elemento[1]["costo"]
    )

    ids = [gen_id for gen_id, _ in datos]

    potencias_minimas = np.array([
        info["potencia_min"] for _, info in datos
    ])

    potencias_maximas = np.array([
        info["potencia_max"] for _, info in datos
    ])

    potencias_despachadas = np.array([
        despacho_por_id.get(gen_id, 0.0)
        for gen_id in ids
    ])

    posiciones = np.arange(len(ids))
    altura = max(10, len(ids) * 0.035)

    figura, ax = plt.subplots(figsize=(12, altura))

    ax.barh(
        posiciones,
        potencias_despachadas,
        label="Potencia despachada",
        alpha=0.85
    )

    ax.scatter(
        potencias_minimas,
        posiciones,
        marker="|",
        s=100,
        label="Potencia mínima"
    )

    ax.scatter(
        potencias_maximas,
        posiciones,
        marker="|",
        s=100,
        label="Potencia máxima"
    )

    ax.set_ylabel("Generadores ordenados por costo operativo")
    ax.set_xlabel("Potencia activa [MW]")

    # Se muestran etiquetas cada diez generadores para facilitar
    # la lectura del eje vertical.
    paso = 10

    ax.set_yticks(posiciones[::paso])
    ax.set_yticklabels(
        [ids[i] for i in range(0, len(ids), paso)],
        fontsize=8
    )

    ax.grid(axis="x", alpha=0.3)
    ax.legend()

    guardar_grafico(
        figura,
        "01_despacho_orden_merito",
        "Figura 1. Despacho económico de los generadores "
        "ordenados según su costo operativo."
    )

    plt.show()
    plt.close(figura)


# ============================================================
# 2. BALANCE ENTRE GENERACIÓN Y DEMANDA
# ============================================================

def graficar_balance(topologia, despacho):
    """
    Compara la potencia total generada con la demanda del sistema.

    Args:
        topologia: Diccionario con la información de la red,
            incluyendo la demanda total.
        despacho: Diccionario con los resultados del despacho
            económico.
    """
    generacion = despacho["potencia_total_despachada"]
    demanda = topologia["demanda_total"]

    diferencia = generacion - demanda

    etiquetas = ["Generación total", "Demanda total"]
    valores = [generacion, demanda]

    figura, ax = plt.subplots(figsize=(8, 5))

    barras = ax.bar(etiquetas, valores, alpha=0.85)

    ax.set_ylabel("Potencia activa [MW]")
    ax.grid(axis="y", alpha=0.3)

    ax.bar_label(
        barras,
        fmt="%.2f MW",
        padding=3
    )

    ax.text(
        0.5,
        0.90,
        f"Diferencia: {diferencia:.2f} MW",
        transform=ax.transAxes,
        ha="center",
        fontsize=11
    )

    guardar_grafico(
        figura,
        "02_balance_generacion_demanda",
        "Figura 2. Comparación entre la potencia total generada "
        "y la demanda total del sistema."
    )

    plt.show()
    plt.close(figura)


# ============================================================
# 3. PERFIL DE MAGNITUD DE VOLTAJE POR NODO
# ============================================================

def graficar_perfil_voltaje(ids_nodos, voltajes):
    """
    Grafica la magnitud del voltaje calculado en cada nodo.

    Args:
        ids_nodos: Identificadores de los nodos de la red.
        voltajes: Voltajes nodales obtenidos mediante la resolución
            del sistema de ecuaciones.
    """
    magnitudes = np.abs(voltajes)

    figura, ax = plt.subplots(figsize=(14, 5))

    ax.plot(
        ids_nodos,
        magnitudes,
        linewidth=0.8,
        label="Magnitud de voltaje"
    )

    ax.axhline(
        VOLTAJE_REFERENCIA_PU,
        linestyle="--",
        label="Voltaje de referencia"
    )

    ax.set_xlabel("Identificador del nodo")
    ax.set_ylabel("Magnitud de voltaje [p.u.]")

    ax.ticklabel_format(
        axis="y",
        style="plain",
        useOffset=False
    )

    ax.grid(True, alpha=0.3)
    ax.legend()

    guardar_grafico(
        figura,
        "03_perfil_voltaje_nodal",
        "Figura 3. Perfil de magnitud de voltaje de los nodos "
        "de la red."
    )

    plt.show()
    plt.close(figura)


# ============================================================
# 4. FLUJO DE POTENCIA ACTIVA POR LÍNEA
# ============================================================

def graficar_flujos(flujos):
    """
    Grafica los flujos de potencia activa de las líneas más exigidas.

    Se seleccionan las líneas con mayor magnitud de flujo absoluto
    y se ordenan según su flujo de potencia activa.

    Args:
        flujos: Diccionario con los resultados del cálculo de
            flujos de potencia en las líneas de transmisión.
    """
    seleccion = sorted(
        flujos.items(),
        key=lambda elemento: abs(elemento[1]["flujo_mw"]),
        reverse=True
    )[:CANTIDAD_LINEAS_GRAFICO]

    seleccion.sort(
        key=lambda elemento: elemento[1]["flujo_mw"]
    )

    ids_lineas = [
        linea_id for linea_id, _ in seleccion
    ]

    valores_flujo = np.array([
        info["flujo_mw"] for _, info in seleccion
    ])

    figura, ax = plt.subplots(figsize=(11, 7))

    ax.barh(
        ids_lineas,
        valores_flujo,
        alpha=0.85
    )

    ax.axvline(0, color="black", linewidth=0.8)

    ax.set_xlabel("Flujo de potencia activa [MW]")
    ax.set_ylabel("Líneas de transmisión")

    ax.grid(axis="x", alpha=0.3)

    guardar_grafico(
        figura,
        "04_flujo_potencia_lineas",
        f"Figura 4. Flujos estimados de potencia activa "
        f"en las {len(seleccion)} líneas con mayor flujo absoluto."
    )

    plt.show()
    plt.close(figura)


# ============================================================
# 5. PORCENTAJE DE UTILIZACIÓN DE LAS LÍNEAS
# ============================================================

def graficar_utilizacion(flujos):
    """
    Grafica el porcentaje de utilización de las líneas más exigidas.

    Se seleccionan las líneas con mayor porcentaje de utilización
    y se comparan con el límite de capacidad del 100 %.

    Args:
        flujos: Diccionario con los resultados del cálculo de
            flujos de potencia y utilización de las líneas.
    """
    seleccion = sorted(
        flujos.items(),
        key=lambda elemento: elemento[1]["utilizacion_pct"],
        reverse=True
    )[:CANTIDAD_LINEAS_GRAFICO]

    seleccion.sort(
        key=lambda elemento: elemento[1]["utilizacion_pct"]
    )

    ids_lineas = [
        linea_id for linea_id, _ in seleccion
    ]

    utilizaciones = np.array([
        info["utilizacion_pct"] for _, info in seleccion
    ])

    figura, ax = plt.subplots(figsize=(11, 7))

    ax.barh(
        ids_lineas,
        utilizaciones,
        alpha=0.85
    )

    ax.axvline(
        100,
        linestyle="--",
        label="Límite de capacidad (100 %)"
    )

    ax.set_xlabel("Utilización de capacidad [%]")
    ax.set_ylabel("Líneas de transmisión")

    ax.grid(axis="x", alpha=0.3)
    ax.legend()

    guardar_grafico(
        figura,
        "05_utilizacion_lineas",
        f"Figura 5. Porcentaje de utilización de las "
        f"{len(seleccion)} líneas más exigidas de la red."
    )

    plt.show()
    plt.close(figura)


# ============================================================
# FUNCIÓN PRINCIPAL
# ============================================================

def main():
    """
    Ejecuta la simulación completa del sistema de potencia.

    Genera la red, verifica su conectividad, realiza el despacho
    económico, resuelve los voltajes nodales, calcula los flujos
    por línea y presenta los resultados mediante indicadores
    y gráficos.
    """
    print("=" * 65)
    print("SIMULACIÓN DE SISTEMA DE POTENCIA")
    print("=" * 65)

    print("Parámetros sintéticos y reproducibles.")
    print(f"Semilla: {SEMILLA}")
    print(f"Nodos solicitados: {CANTIDAD_NODOS}")

    # 1. Generación de la red
    sistema = generar_red(
        cantidad_nodos=CANTIDAD_NODOS,
        semilla=SEMILLA,
        cantidad_generadores=CANTIDAD_GENERADORES
    )

    topologia = sistema.obtener_topologia()

    print("\n--- Topología ---")
    print(f"Nodos: {topologia['cantidad_nodos']}")
    print(f"Líneas: {topologia['cantidad_lineas']}")
    print(f"Generadores: {topologia['cantidad_generadores']}")
    print(f"Cargas: {topologia['cantidad_cargas']}")
    print(f"Demanda total: {topologia['demanda_total']:.2f} MW")

    # 2. Verificación de conectividad
    if not sistema.verificar_conexa(NODO_REFERENCIA):
        raise RuntimeError("La red generada no es conexa.")

    print("\nLa red es conexa.")

    # 3. Despacho económico
    despacho = sistema.despacho_economico()

    print("\n--- Despacho económico ---")
    print(f"Despacho exitoso: {despacho['exito']}")
    print(
        f"Potencia despachada: "
        f"{despacho['potencia_total_despachada']:.2f} MW"
    )
    print(
        f"Demanda insatisfecha: "
        f"{despacho['demanda_insatisfecha']:.2f} MW"
    )
    print(f"Costo total: ${despacho['costo_total']:,.2f}/h")
    print(
        f"Generadores en servicio: "
        f"{len(despacho['generadores_despachados'])}"
    )

    if not despacho["exito"]:
        raise RuntimeError(
            "El despacho no logró satisfacer la demanda."
        )

    # 4. Resolución de voltajes
    ids_nodos, voltajes = sistema.resolver_voltajes(
        nodo_ref=NODO_REFERENCIA,
        v_ref=VOLTAJE_REFERENCIA_PU,
        s_base=POTENCIA_BASE_MVA
    )

    if not np.isfinite(voltajes).all():
        raise RuntimeError(
            "La solución contiene voltajes no finitos."
        )

    magnitudes = np.abs(voltajes)

    print("\n--- Voltajes nodales ---")
    print(f"Voltaje mínimo: {magnitudes.min():.6f} p.u.")
    print(f"Voltaje máximo: {magnitudes.max():.6f} p.u.")
    print(f"Voltaje promedio: {magnitudes.mean():.6f} p.u.")
    idx_max = int(np.argmax(magnitudes))
    print(f"Nodo de voltaje máximo: {ids_nodos[idx_max]}")

    # 5. Cálculo de flujos por línea
    flujos = sistema.calcular_flujos_lineas(
        nodo_ref=NODO_REFERENCIA,
        v_ref=VOLTAJE_REFERENCIA_PU,
        s_base=POTENCIA_BASE_MVA
    )

    valores_flujo = np.array([
        info["flujo_mw"] for info in flujos.values()
    ])

    utilizaciones = np.array([
        info["utilizacion_pct"] for info in flujos.values()
    ])

    sobrecargas = sum(
        info["sobrecargada"] for info in flujos.values()
    )

    print("\n--- Flujos de potencia ---")
    print(f"Líneas procesadas: {len(flujos)}")
    print(
        f"Flujo absoluto máximo: "
        f"{np.max(np.abs(valores_flujo)):.2f} MW"
    )
    print(f"Utilización máxima: {utilizaciones.max():.2f} %")
    print(f"Líneas sobrecargadas: {sobrecargas}")

    ordenadas = sorted(
        flujos.items(),
        key=lambda e: e[1]["utilizacion_pct"],
        reverse=True
    )
    print("\nLíneas más exigidas:")
    for linea_id, info in ordenadas[:5]:
        print(
            f"  {linea_id}: flujo {info['flujo_mw']:.2f} MW, "
            f"utilización {info['utilizacion_pct']:.2f} %"
        )
    print("Sobrecargadas:", [i for i, v in flujos.items() if v["sobrecargada"]])

    # 6. Indicadores adicionales
    print("\n--- Indicadores del sistema ---")
    print(
        f"Costo total de operación: "
        f"${despacho['costo_total']:,.2f}/h"
    )
    costo_medio = despacho["costo_total"] / despacho["potencia_total_despachada"]
    print(f"Costo medio: ${costo_medio:.2f}/MWh")
    print(
        f"Generadores en servicio: {len(despacho['generadores_despachados'])} "
        f"de {topologia['cantidad_generadores']}"
    )
    balance = (
        despacho["potencia_total_despachada"]
        - topologia["demanda_total"]
    )

    print(f"Balance generación-demanda: {balance:.2f} MW")

    # Imprime el generador marginal (último despachado en el orden de
    # mérito) y la carga con mayor demanda 

    despachados = despacho["generadores_despachados"]
    ultimo = max(
        despachados, 
        key=lambda d: sistema.obtener_generador(
            d["generador_id"]).get_costo_operativo()
    )
        
    gen = sistema.obtener_generador(ultimo["generador_id"])
    
    print("\n--- Generador marginal ---")
    print(f"ID: {gen.get_id()} ({gen.nombre})")
    print(f"Nodo: {gen.get_nodo()}")
    print(f"Costo operativo: ${gen.get_costo_operativo():.2f}/MWh")
    print(f"Despachado: {ultimo['potencia_despachada']:.2f} MW "
        f"de {gen.get_potencia_max():.2f} MW")
    
    n_cargas = topologia["cantidad_cargas"]
    mayor = max(
        (sistema.obtener_carga(f"C{k}") for k in range(n_cargas)),
        key=lambda c: c.get_demanda()
    )
    
    print("\n--- Carga de mayor demanda ---")
    print(f"ID: {mayor.get_id()} | Nodo: {mayor.get_nodo()}")
    print(
        f"Tipo: {mayor.tipo_carga} | Demanda: {mayor.get_demanda():.2f} MW"
    )
    
    esperar_tecla()

    print("\nGenerando gráficos...")

    # 7. Generación de los cinco gráficos
    graficar_despacho(topologia, despacho)
    graficar_balance(topologia, despacho)
    graficar_perfil_voltaje(ids_nodos, voltajes)
    graficar_flujos(flujos)
    graficar_utilizacion(flujos)

    print("\nGráficos generados correctamente.")
    print("Se guardaron en formato PDF y PNG.")


if __name__ == "__main__":
    main()
