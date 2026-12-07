from collections import deque

import numpy as np

from elementos_red import Generador, Carga, LineaTransmision


class SistemaPotencia:
    """
    Gestora de la red de potencia con despacho económico y flujo DC.

    Utiliza tablas hash (O(1)) para acceder a los elementos por id,
    Timsort (O(n log n)) para ordenamiento de generadores y Numpy para
    construir y resolver la matriz de admitancia.
    """
    # Voltaje nominal del sistema en [p.u.]
    V_NOMINAL = 1.0

    def __init__(self):
        """
        Inicializa la clase gestora con diccionarios vacíos.
        """
        self.__generadores = {}  # Almacena generadores
        self.__cargas = {}  # Almacena cargas
        self.__lineas = {}  # Almacena líneas de transmisión
        self.__nodos = set()  # Almacena nodos

        self.__demanda_total = 0.0  # Almacena la demanda total

        # Almacena los generadores ordenados
        self.__generadores_ordenados = None

    def agregar_generador(self, generador: Generador):
        """
        Agrega un generador al sistema de potencia.

        Complejidad O(1) - inserción a tabla hash.

        Args:
            generador(Generador): Objeto Generador a añadir.
        """
        if not isinstance(generador, Generador):
            raise TypeError("El argumento debe ser de tipo Generador")

        # Obtiene el id del generador
        id_gen = generador.get_id()

        # Verifica que no haya un generador con el mismo id en el sistema
        if id_gen in self.__generadores:
            raise ValueError(
                "Ya existe un generador con ese id en el sistema"
            )
        # Agrega el generador y su nodo de conexión
        self.__generadores[id_gen] = generador
        self.__nodos.add(generador.get_nodo())

        # Invalida el caché de generadores ordenados
        self.__generadores_ordenados = None

    def agregar_carga(self, carga: Carga):
        """
        Agrega una carga a la red.

        Complejidad O(1) - inserción a tabla hash.

        Args:
            carga(Carga): Objeto Carga a añadir.
        """
        if not isinstance(carga, Carga):
            raise TypeError("El argumento debe ser de tipo Carga")

        # Obtiene el id de la carga
        id_carga = carga.get_id()

        # Verifica si ya existe una carga con el mismo id
        if id_carga in self.__cargas:
            raise ValueError(
                "Ya existe una carga con ese id en el sistema"
            )

        # Si no existe una carga con el mismo id, se agrega y se
        # actualiza la demanda, además, se guarda su nodo de conexión
        self.__cargas[id_carga] = carga
        self.__nodos.add(carga.get_nodo())

        # Actualiza la demanda total del sistema
        self.__demanda_total += carga.get_demanda()

    def agregar_linea(self, linea: LineaTransmision):
        """
        Agrega una línea de transmisión a la red.

        Complejidad O(1) - inserción a tabla hash.

        Args:
            linea(LineaTransmision): Objeto LineaTransmision a añadir.
        """

        if not isinstance(linea, LineaTransmision):
            raise TypeError(
                "El argumento debe ser de tipo LineaTransmision"
            )

        # Obtiene el id de la línea
        id_linea = linea.get_id()

        # Verifica si ya existe una línea con el mismo id
        if id_linea in self.__lineas:
            raise ValueError(
                "Ya existe una línea con ese id en el sistema"
            )

        # Si no existe una línea con el mismo id, se agrega al sistema.
        self.__lineas[id_linea] = linea

        # Registra los nodos extremos de cada línea, el set ignora los
        # elementos repetidos - O(1)
        self.__nodos.add(linea.get_nodo_origen())
        self.__nodos.add(linea.get_nodo_destino())

    def ordenar_generadores(self) -> list:
        """
        Ordena los generadores por costo operativo, de menor a mayor.

        Usa Timsort (sorted): O(n log n) en el peor caso, estable.
        Complejidad: O(1) si existe caché, O(n log n) la primera vez.

        Returns:
            list: Generadores ordenados por costo.
        """
        if self.__generadores_ordenados is None:
            self.__generadores_ordenados = sorted(
                self.__generadores.values(),
                key=lambda gen: gen.get_costo_operativo()
            )

        return self.__generadores_ordenados

########################### DESPACHO ECONOMICO ###########################

    def despacho_economico(self) -> dict:
        """
        Algoritmo de despacho económico simplificado.

        Enciende generadores en orden de menor a mayor costo operativo
        hasta satisfacer la demanda total.

        Análisis de complejidad:
        - Ordenamiento por costo (Timsort con caché): O(n log n) la
          primera vez, O(1) en llamadas siguientes sin cambios en los
          generadores.
        - Iteración para despacho: O(n)

        Complejidad total: O(n log n) + O(n) = O(n log n) la primera vez,
        O(1) + O(n) = O(n) después.

        Returns:
            dict: Resultado del despacho con generadores seleccionados y
                costos asociados.
        """

        # Validación inicial: Si no hay generadores, no se puede
        # despachar
        if not self.__generadores:
            return {
                "generadores_despachados": [],
                "potencia_total_despachada": 0.0,
                "costo_total": 0.0,
                "demanda_insatisfecha": self.__demanda_total,
                "exito": False,
                "error": "No hay generadores en la red"
            }

        # Paso 1: Ordenar los generadores por costo operativo de menor
        # a mayor (usa caché) [O(nlogn) ó O(1)]
        lista_generadores = self.ordenar_generadores()

        # Paso 2: Despacho económico [O(n)]
        potencia_despachada = 0.0
        costo_total = 0.0
        generadores_en_servicio = []

        for generador in lista_generadores:
            # Si ya se cubrió la demanda, se detiene el despacho
            if potencia_despachada >= self.__demanda_total:
                break

            # Límites del sistema y potencia requerida
            potencia_minima = generador.get_potencia_min()
            potencia_maxima = generador.get_potencia_max()

            potencia_requerida = (
                self.__demanda_total - potencia_despachada
            )

            # Si la potencia requerida es menor que la potencia mínima
            # del generador, no se enciende dicho generador y se
            # continua con el siguiente
            if potencia_requerida < potencia_minima:
                continue

            # Despachar el mínimo entre lo maximo disponible y lo
            # requerido
            potencia_a_despachar = min(potencia_maxima, potencia_requerida)

            # Acumular en los contadores
            potencia_despachada += potencia_a_despachar

            costo_generador = (
                potencia_a_despachar * generador.get_costo_operativo()
            )

            costo_total += costo_generador

            generadores_en_servicio.append({
                "generador_id": generador.get_id(),
                "generador_nombre": generador.nombre,
                "potencia_despachada": potencia_a_despachar,
                "costo_operativo": generador.get_costo_operativo(),
                "costo_generador": costo_generador
            })

        # Cálculo de demanda insatisfecha y éxito del despacho
        demanda_insatisfecha = max(
            0, self.__demanda_total - potencia_despachada
        )

        exito = demanda_insatisfecha < 0.01   # Tolerancia numérica

        return {
            "generadores_despachados": generadores_en_servicio,
            "potencia_total_despachada": round(potencia_despachada, 2),
            "costo_total": round(costo_total, 2),
            "demanda_insatisfecha": round(demanda_insatisfecha, 2),
            "exito": exito
        }

    def obtener_generador(self, id_generador: str) -> Generador:
        """
        Obtiene un generador por su id.

        Complejidad: O(1) - acceso directo en tabla hash

        Args:
            id_generador (str): id del generador.

        Returns:
            Generador: El generador con ese id.
        """
        try:
            return self.__generadores[id_generador]
        except KeyError:
            raise KeyError(
                f"No existe un generador con id '{id_generador}'"
            ) from None
        

    def obtener_carga(self, id_carga: str) -> Carga:
        """
        Obtiene una carga por su id.

        Complejidad: O(1) - acceso directo en tabla hash.

        Args:
            id_carga (str): id de la carga.

        Returns:
            Carga: La carga con ese id.
        """
        try:
            return self.__cargas.get(id_carga)

        except KeyError:
            raise KeyError(
                f"No existe una carga con el id '{id_carga}'"
            ) from None

    def obtener_topologia(self) -> dict:
        """
        Retorna un resumen de la topología de la red.

        Complejidad: O(n) con n el número de generadores, por el
        diccionario con el detalle de cada uno. Los conteos son O(1).

        Returns:
            dict: Cantidad de generadores, cargas, líneas y nodos, 
                demanda total y detalle de cada generador.
        """
        return {
            "cantidad_generadores": len(self.__generadores),
            "cantidad_cargas": len(self.__cargas),
            "cantidad_lineas": len(self.__lineas),
            "cantidad_nodos": len(self.__nodos),
            "demanda_total": self.__demanda_total,
            "generadores": {
                gen_id: {
                    "nombre": gen.nombre,
                    "potencia_max": gen.get_potencia_max(),
                    "potencia_min": gen.get_potencia_min(),
                    "costo": gen.get_costo_operativo()
                }
                for gen_id, gen in self.__generadores.items()
            }
        }

######################### FLUJO DE POTENCIA DC ##############################

    def construir_adyacencia(self) -> dict:
        """
        Construye la lista de adyacencia de la red (nodo -> vecinos).

        Complejidad: O(N + L), con N la cantidad de nodos y L la
            cantidad de líneas en el sistema.

        Returns:
            dict: Para cada nodo, la lista de nodos unidos a él por una
                línea.
        """
        # Crea un diccionario con claves: número del nodo y valor:
        # una lista vacía de vecinos.
        lista_adyacencia = {nodo: [] for nodo in self.__nodos}

        for linea in self.__lineas.values():
            # Obtiene el nodo de origen y el nodo de destino de cada
            # línea
            origen = linea.get_nodo_origen()
            destino = linea.get_nodo_destino()

            # Crea un enlace físico entre dos nodos
            lista_adyacencia[origen].append(destino)
            lista_adyacencia[destino].append(origen)

        return lista_adyacencia

    def verificar_conexa(self, nodo_inicio: int) -> bool:
        """
        Verifica con BFS que todos los nodos sean alcanzables.

        Usa una cola FIFO (deque) y un set de visitados para evitar ciclos.

        Complejidad: O(N + L), con N la cantidad de nodos y L la
            cantidad de líneas en el sistema.

        Args:
            nodo_inicio (int): Nodo desde el que parte la exploración.

        Returns:
            bool: True si desde nodo_inicio se llega a todos los demás
                nodos y False en caso contrario.
        """
        # Verifica que el nodo_inicio exista en la red.
        if nodo_inicio not in self.__nodos:
            raise ValueError("El nodo de inicio no existe en la red")

        lista_adyacencia = self.construir_adyacencia()

        cola_revision = deque([nodo_inicio])

        # Protección contra bucles, evita duplicados
        visitados = set([nodo_inicio])

        while len(cola_revision) > 0:
            # Extrae el nodo más antiguo de la fila
            nodo_actual = cola_revision.popleft()

            # Si el vecino no fue visitado, se agrega al set de visitados
            # y al final de la cola de revisión
            for vecino in lista_adyacencia[nodo_actual]:
                if vecino not in visitados:
                    visitados.add(vecino)
                    cola_revision.append(vecino)

        return len(visitados) == len(self.__nodos)

    def construir_ybus(self) -> tuple:
        """
        Construye la matriz de admitancia nodal compleja (y_bus).

        Cada línea se modela mediante una reactancia serie pura. Su
        admitancia es y = 1 / (j*x). Los aportes se suman en la diagonal
        y se restan fuera de ella.

        Complejidad: O(N^2 + L log N), con N nodos y L líneas.
        La matriz densa requiere O(N^2) operaciones de inicialización.

        Returns:
            tuple: (y_bus, ids_nodos), donde y_bus es la matriz
                compleja de admitancias e ids_nodos contiene los
                identificadores ordenados de las barras.
        """
        # Si la red no tiene líneas, no se puede construir y_bus
        if not self.__lineas:
            raise ValueError("La red no tiene líneas de transmisión")

        # Identificadores de nodos ordenados
        ids_nodos = np.array(sorted(self.__nodos))

        # Extrae los datos de todas las líneas
        lineas = list(self.__lineas.values())

        nodos_origen = np.array([
            linea.get_nodo_origen() for linea in lineas
        ])
        nodos_destino = np.array([
            linea.get_nodo_destino() for linea in lineas
        ])
        reactancias = np.array([linea.get_reactancia() for linea in lineas])

        # Admitancias complejas de las líneas con y = 1 / (j*x)
        admitancias = 1.0 / (1j * reactancias)

        # Posiciones de los extremos de cada línea en y_bus
        posicion_origen = np.searchsorted(ids_nodos, nodos_origen)
        posicion_destino = np.searchsorted(ids_nodos, nodos_destino)

        # Inicializa la matriz compleja
        cantidad_nodos = len(ids_nodos)
        y_bus = np.zeros((cantidad_nodos, cantidad_nodos), dtype=complex)

        # Acumula las admitancias en la diagonal: celdas (i, i) y (j, j)
        np.add.at(y_bus, (posicion_origen, posicion_origen), admitancias)
        np.add.at(
            y_bus, (posicion_destino, posicion_destino), admitancias
        )

        # Acumula los aportes fuera de la diagonal: 
        # celdas (i, j) y (j, i)
        np.add.at(y_bus, (posicion_origen, posicion_destino), -admitancias)
        np.add.at(
            y_bus, (posicion_destino, posicion_origen), -admitancias
        )

        return y_bus, ids_nodos

    def calcular_inyecciones(self, ids_nodos: np.ndarray,
                             s_base: float) -> np.ndarray:
        """
        Calcula la potencia neta inyectada por cada nodo [p.u.].

        Suma la potencia despachada de los generadores de cada nodo y
        resta la demanda de las cargas, dividiendo por la potencia base.

        Complejidad: O((G + C + N) log(G + C + N)) con G generadores, C
        cargas y N nodos en la red. Domina el ordenamiento del despacho
        (solo la primera vez, luego usa caché) y np.isin, que ordena.

        Args:
            ids_nodos (np.ndarray): Ids de los nodos, ordenados.
            s_base (float): Potencia base del sistema [MVA].

        Returns:
            np.ndarray: Inyección neta por nodo [p.u.], en el orden de
                ids_nodos.
        """
        # Obtiene los datos de cada generador despachado
        despacho = self.despacho_economico()["generadores_despachados"]

        # Arma dos arreglos para los generadores despachados: uno con el
        # nodo donde está cada uno y otro con su potencia en MW
        nodos_generadores = np.array([
            self.__generadores[d["generador_id"]].get_nodo()
            for d in despacho
        ])
        potencia_generadores = np.array([
            d["potencia_despachada"] for d in despacho
        ])

        # Arma los mismos dos arreglos para las cargas, uno con el nodo
        # al que están conectadas y otro con su demanda en MW
        cargas = list(self.__cargas.values())
        nodos_cargas = np.array([
            c.get_nodo() for c in cargas
        ])
        demanda_cargas = np.array([
            c.get_demanda() for c in cargas
        ])

        # Verifica que cada generador y carga esté en un nodo que tenga
        # líneas
        nodos_elementos = np.concatenate([nodos_generadores, nodos_cargas])
        if not np.isin(nodos_elementos, ids_nodos).all():
            raise ValueError(
                "Hay generadores o cargas conectados a nodos sin líneas"
            )

        # Convierte el id de cada nodo en su posición dentro del vector
        # de inyecciones de cada elemento
        posicion_generadores = np.searchsorted(
            ids_nodos, nodos_generadores
        )
        posicion_cargas = np.searchsorted(ids_nodos, nodos_cargas)

        # Suma la generación y resta la demanda en la posición de cada
        # nodo.
        inyeccion = np.zeros(len(ids_nodos))
        np.add.at(inyeccion, posicion_generadores, potencia_generadores)
        np.add.at(inyeccion, posicion_cargas, -demanda_cargas)

        # Pasa de MW a p.u. dividiendo por la potencia base
        inyeccion_neta = inyeccion / s_base

        return inyeccion_neta

    def resolver_voltajes(self, nodo_ref: int, v_ref: float,
                          s_base: float) -> tuple:
        """
        Resuelve Y * V = I con un nodo de referencia a voltaje fijo.

        Se fija el voltaje del nodo de referencia, se elimina su fila
        y columna y se resuelve el sistema reducido con numpy.linalg.solve.

        Complejidad: O(N^3) por la resolución del sistema lineal.

        Args:
            nodo_ref (int): Nodo de referencia.
            v_ref (float): Voltaje del nodo de referencia [p.u.].
            s_base (float): Potencia base del sistema [MVA].

        Returns:
            tuple: (ids_nodos, voltajes) con los voltajes complejos por 
                nodo [p.u.].
        """
        # Construye la matriz de admitancia nodal y los ids de los nodos
        y_bus, ids_nodos = self.construir_ybus()

        # Valida que el nodo de referencia exista en la red
        if nodo_ref not in ids_nodos:
            raise ValueError("El nodo de referencia no existe en la red")

        # Valida que todos los nodos sean alcanzables desde el nodo de
        # referencia. En caso de existir nodos aislados el sistema no
        # tiene solución única
        if not self.verificar_conexa(nodo_ref):
            raise ValueError("La red no es conexa: hay nodos aislados")

        # Calcula la potencia neta inyectada en cada nodo [p.u.]
        potencia = self.calcular_inyecciones(ids_nodos, s_base)

        # Convierte la potencia en corriente inyectada con I = P/V_nom
        # Los generadores y cargas se modelan como fuentes de corriente
        # constante calculadas con el voltaje nominal del sistema
        corriente = (potencia / self.V_NOMINAL).astype(complex)

        # Convierte el voltaje de referencia a complejo
        v_ref_complejo = complex(v_ref)

        # Máscaras booleanas: referencia marca el nodo de referencia y
        # nodos_libres marca los demás, cuyo voltaje se desconoce
        referencia = ids_nodos == nodo_ref
        nodos_libres = ~referencia

        # Quita la fila y columna del nodo de referencia de y_bus
        # (y_ref) y toma su columna vista desde los nodos libres
        # (y_libres). La función ravel la pasa de columna a vector plano
        y_ref = y_bus[np.ix_(nodos_libres, nodos_libres)]
        y_libres = y_bus[np.ix_(nodos_libres, referencia)].ravel()

        # Pasa al lado derecho el aporte del voltaje conocido del nodo de
        # referencia: y_ref * v_libres = I_libres - y_libres * v_ref
        lado_derecho = corriente[nodos_libres] - y_libres * v_ref_complejo

        # Resuelve el sistema lineal reducido para los nodos libres
        v_libres = np.linalg.solve(y_ref, lado_derecho)

        # Arma el vector completo: el nodo de referencia queda en v_ref y
        # los nodos libres reciben el voltaje calculado
        voltajes = np.full(len(ids_nodos), v_ref_complejo, dtype=complex)
        voltajes[nodos_libres] = v_libres

        return ids_nodos, voltajes

    def calcular_flujos_lineas(
        self, nodo_ref: int, v_ref: float, s_base: float
    ) -> dict:
        """
        Calcula los flujos estimados de potencia activa y reactiva por 
        línea y verifica si se supera su capacidad máxima.

        Utiliza los voltajes nodales obtenidos mediante
        resolver_voltajes() y un modelo las líneas mediante reactancias
        serie puras.

        Complejidad: O(N^3 + L log N), con N nodos y L líneas.

        Args:
            nodo_ref (int): Nodo de referencia.
            v_ref (float): Voltaje de referencia [p.u.].
            s_base (float): Potencia base del sistema [MVA].

        Returns:
            dict: Resultados de flujo y verificación por línea.
        """
        # Obtiene los voltajes nodales
        ids_nodos, voltajes = self.resolver_voltajes(
            nodo_ref, v_ref, s_base
        )

        # Diccionario para almacenar los resultados
        resultados = {}

        # Recorre las líneas del sistema
        for linea in self.__lineas.values():

            # Obtiene los nodos extremos de la línea
            nodo_origen = linea.get_nodo_origen()
            nodo_destino = linea.get_nodo_destino()

            # Obtiene las posiciones de los nodos en los arreglos
            posicion_origen = np.searchsorted(ids_nodos, nodo_origen)
            posicion_destino = np.searchsorted(ids_nodos, nodo_destino)

            # Obtiene los voltajes de los nodos extremos
            v_origen = voltajes[posicion_origen]
            v_destino = voltajes[posicion_destino]

            # Obtiene la reactancia y capacidad de la línea
            reactancia = linea.get_reactancia()
            capacidad = linea.get_capacidad_linea()

            # Calcula la corriente de la línea en p.u.
            corriente_linea = (v_origen - v_destino) / (1j * reactancia)

            # Calcula la potencia compleja en MW y MVAr
            potencia_compleja = (
                v_origen * np.conj(corriente_linea) * s_base
            )

            # Separa las componentes activa y reactiva
            flujo_mw = float(np.real(potencia_compleja))
            flujo_mvar = float(np.imag(potencia_compleja))

            # Calcula el porcentaje de utilización
            utilizacion = abs(flujo_mw) / capacidad * 100

            # Verifica si se supera la capacidad activa de la línea
            sobrecargada = abs(flujo_mw) > capacidad

            # Almacena los resultados utilizando el ID de la línea
            resultados[linea.get_id()] = {
                "nodo_origen": nodo_origen,
                "nodo_destino": nodo_destino,
                "flujo_mw": round(flujo_mw, 2),
                "flujo_mvar": round(flujo_mvar, 2),
                "capacidad_mw": capacidad,
                "utilizacion_pct": round(utilizacion, 2),
                "sobrecargada": sobrecargada
            }

        return resultados