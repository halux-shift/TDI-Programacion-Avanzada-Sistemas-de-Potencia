"""
Generador de datos sintéticos para una red de potencia de tamaño
arbitrario.

Solo genera los argumentos de cada elemento y llama a los
constructores y métodos de las clases del proyecto.
"""

import numpy as np

from elementos_red import Carga, Generador, LineaTransmision
from sistema_potencia import SistemaPotencia

# Tecnologías: (nombre, probabilidad, costo mínimo, costo máximo) [$/MWh]
TECNOLOGIAS = (
    ("Solar", 0.20, 1.0, 5.0),
    ("Eolica", 0.15, 2.0, 8.0),
    ("Hidro", 0.25, 10.0, 25.0),
    ("Carbon", 0.15, 35.0, 55.0),
    ("Gas", 0.20, 55.0, 85.0),
    ("Diesel", 0.05, 110.0, 160.0),
)

def generar_red(cantidad_nodos: int, semilla: int = 0,
                cantidad_generadores: int = None) -> SistemaPotencia:
    """
    Genera y devuelve un SistemaPotencia poblado con datos inventados.

    Topología: árbol aleatorio (garantiza conectividad) más líneas
    extra que forman mallas. Cada elemento se crea con los argumentos de
    su constructor: Generador(id, nombre, potencia_max, potencia_min,
    costo_operativo, nodo), Carga(id, nombre, tipo_carga, demanda, nodo)
    y LineaTransmision(id, nombre, capacidad_linea, nodo_origen,
    nodo_destino, reactancia).

    Args:
        cantidad_nodos (int): Cantidad de nodos (mínimo 10).
        semilla (int): Semilla del generador aleatorio.
        cantidad_generadores (int): Cantidad de generadores. Por defecto,
            una décima parte de los nodos (mínimo 5).

    Returns:
        SistemaPotencia: Sistema con generadores "G<k>", cargas "C<k>"
            y líneas "L<k>" ya agregados.
    """
    if cantidad_nodos < 10:
        raise ValueError("La red debe tener al menos 10 nodos")

    rng = np.random.default_rng(semilla)
    ids = np.arange(1, cantidad_nodos + 1)

    # --- Líneas: árbol aleatorio + líneas extra (mallas) ---
    # El nodo i+1 se conecta a un nodo anterior elegido al azar
    destinos_arbol = ids[1:]
    origenes_arbol = (
        rng.random(cantidad_nodos - 1) * np.arange(1, cantidad_nodos)
    ).astype(int) + 1

    # Se agregan N//2 líneas adicionales entre pares de nodos distintos
    # elegidos al azar
    n_extra = cantidad_nodos // 2
    origenes_extra = rng.integers(1, cantidad_nodos + 1, n_extra)
    # El desplazamiento entre 1 y n-1 asegura origen != destino
    destinos_extra = (
        (origenes_extra - 1 + rng.integers(1, cantidad_nodos, n_extra)) 
        % cantidad_nodos + 1
    )

    origenes = np.concatenate([origenes_arbol, origenes_extra])
    destinos = np.concatenate([destinos_arbol, destinos_extra])
    n_lineas = len(origenes)
    reactancias = rng.uniform(0.05, 0.40, n_lineas)  # [p.u.]
    capacidades = rng.uniform(150.0, 600.0, n_lineas)  # [MW]

    # --- Generadores ---
    n_gen = (
        cantidad_generadores
        if cantidad_generadores is not None
        else max(5, cantidad_nodos // 10)
    )

    if n_gen < 1:
        raise ValueError("Debe existir al menos un generador")
    
    nodos_gen = rng.choice(ids, n_gen, replace=n_gen > cantidad_nodos)
    nombres_tec = [t[0] for t in TECNOLOGIAS]
    probabilidades = [t[1] for t in TECNOLOGIAS]
    costo_min = np.array([t[2] for t in TECNOLOGIAS])
    costo_max = np.array([t[3] for t in TECNOLOGIAS])
    tec = rng.choice(len(TECNOLOGIAS), n_gen, p=probabilidades)
    costos = costo_min[tec] + rng.random(n_gen) * (
        costo_max[tec] - costo_min[tec])  # [$/MWh]
    p_max = rng.uniform(100.0, 500.0, n_gen)  # [MW]
    p_min = p_max * rng.uniform(0.0, 0.3, n_gen)  # [MW]

    # --- Cargas ---
    n_carga = int(0.6 * cantidad_nodos)
    nodos_carga = rng.choice(ids, n_carga, replace=False)
    demandas = rng.uniform(1.0, 15.0, n_carga)  # [MW]
    tipos = rng.choice(Carga.TIPOS_CARGA_VALIDOS, n_carga,
                       p=[0.6, 0.3, 0.1])

    sistema = SistemaPotencia()

    # --- Instanciación y registro con los argumentos de cada clase ---
    for k, (t, pm, pn, c, nodo) in enumerate(zip(
            tec.tolist(), p_max.tolist(), p_min.tolist(),
            costos.tolist(), nodos_gen.tolist())):
        sistema.agregar_generador(Generador(
            id=f"G{k}", nombre=f"{nombres_tec[t]}_{k}",
            potencia_max=pm, potencia_min=pn,
            costo_operativo=c, nodo=nodo))

    for k, (tipo, dem, nodo) in enumerate(zip(
            tipos.tolist(), demandas.tolist(), nodos_carga.tolist())):
        sistema.agregar_carga(Carga(
            id=f"C{k}", nombre=f"Carga_{k}", tipo_carga=tipo,
            demanda=dem, nodo=nodo))

    for k, (o, d, cap, x) in enumerate(zip(
            origenes.tolist(), destinos.tolist(),
            capacidades.tolist(), reactancias.tolist())):
        sistema.agregar_linea(LineaTransmision(
            id=f"L{k}", nombre=f"Linea_{o}_{d}", capacidad_linea=cap,
            nodo_origen=o, nodo_destino=d, reactancia=x))

    return sistema
