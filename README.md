# Simulador de Sistemas de Potencia

Proyecto semestral de **EL4203 Programación Avanzada**, Departamento de Ingeniería Eléctrica, Universidad de Chile.

- **Integrantes:** Danae Merillu R. y Belén Cortés F.
- **Profesor:** Jonas Peñailillo P.
- **Auxiliar:** Lucas Marshall R.

## Descripción

Simulador de un sistema eléctrico de potencia escrito en Python, con programación orientada a objetos, estructuras de datos eficientes y procesamiento matricial con NumPy. Permite:

1. **Despacho económico** por orden de mérito: pone en servicio a los generadores de menor a mayor costo operativo hasta cubrir la demanda.
2. **Matriz de admitancia nodal (Ybus)** de la red, construida a partir de la reactancia de cada línea.
3. **Voltajes nodales**, resolviendo el sistema `I = Y·V` con un nodo de referencia.
4. **Flujos por línea**: potencia activa (MW), reactiva (MVAr), utilización de la capacidad y detección de sobrecargas.
5. **Redes sintéticas reproducibles** de tamaño arbitrario, generadas a partir de una semilla.
6. **Benchmark** de rendimiento para redes de distinto tamaño.

## Estructura del repositorio

```
.
├── elementos_red.py          # Clases ElementoRed, Generador, Carga y LineaTransmision
├── sistema_potencia.py       # Clase SistemaPotencia: despacho, Ybus, voltajes y flujos
├── Red_simulada.py           # Generador de redes sintéticas (generar_red)
├── main_hito3.py             # Ejemplo de uso: simulación completa y gráficos
├── benchmark_hito3.py        # Benchmark de rendimiento computacional
├── ejecutar_main.bat         # Ejecuta main_hito3.py (Windows)
├── ejecutar_benchmark.bat    # Ejecuta benchmark_hito3.py (Windows)
├── ejecutar_main.command     # Ejecuta main_hito3.py (Mac)
├── ejecutar_benchmark.command  # Ejecuta benchmark_hito3.py (Mac)
├── ejecutar_main.command     # Ejecuta main_hito3.py (Mac)
├── ejecutar_benchmark.command  # Ejecuta benchmark_hito3.py (Mac)
├── requirements.txt          # Dependencias
├── Dockerfile                # Imagen para ejecutar el simulador con Docker
├── .dockerignore             # Archivos excluidos de la imagen
├── .gitignore                # Archivos excluidos de Git
└── README.md
```

Al ejecutar los programas se crean dos carpetas con los resultados:

- `resultados_main/`: cinco gráficos en PDF y PNG (despacho, balance, perfil de voltaje, flujos y utilización de líneas).
- `resultados_benchmark/`: `mediciones.csv`, `resumen.csv` y un gráfico por operación (adyacencia, conectividad, Ybus y voltajes) en PDF y PNG.

## Requisitos e instalación

- Python 3.8 o superior (no es necesario si se ejecuta con Docker, ver más abajo).
- Bibliotecas: `numpy`, `matplotlib` y `scipy` (esta última es opcional: solo la usa el benchmark para la prueba de Wilcoxon).

```bash
pip install -r requirements.txt
```

o, sin el archivo de requisitos:

```bash
pip install numpy matplotlib scipy
```

## Ejecución

### En Windows

Haz doble clic en el archivo que quieras ejecutar, ubicado en la misma carpeta que los archivos `.py`:

- `ejecutar_main.bat`: simulación completa y gráficos.
- `ejecutar_benchmark.bat`: benchmark de rendimiento (puede tardar unos minutos).

La ventana queda abierta al terminar para que puedas leer los resultados, y el benchmark abre los gráficos y `resumen.csv` al finalizar.

### En Mac

Los scripts están en la carpeta del proyecto, junto a los archivos `.py`:

- `ejecutar_main.command`: simulación completa y gráficos.
- `ejecutar_benchmark.command`: benchmark de rendimiento (puede tardar unos minutos). Al finalizar abre los gráficos y `resumen.csv`.

Pasos:

1. Instala las dependencias una sola vez: `pip3 install -r requirements.txt`.
2. Dales permiso de ejecución una sola vez, desde la terminal y en la carpeta del proyecto:

   ```bash
   chmod +x ejecutar_main.command ejecutar_benchmark.command
   ```

3. Haz doble clic en el script que quieras ejecutar. Se abre en la Terminal.

Si macOS bloquea el archivo por no venir de un desarrollador identificado, haz clic derecho sobre él, elige **Abrir** y confirma. Solo es necesario la primera vez.

### En Mac

Haz doble clic desde el Finder en el archivo que quieras ejecutar, ubicado en la misma carpeta que los archivos `.py`. Se abre en una ventana de Terminal:

- `ejecutar_main.command`: simulación completa y gráficos.
- `ejecutar_benchmark.command`: benchmark de rendimiento (puede tardar unos minutos). Al terminar abre los gráficos y `resumen.csv`.

Antes de usarlos por primera vez, en la Terminal y desde la carpeta del proyecto:

```bash
pip3 install -r requirements.txt
chmod +x ejecutar_main.command ejecutar_benchmark.command
```

Si macOS bloquea la ejecución porque el archivo no viene de un desarrollador identificado, haz clic derecho sobre él, elige **Abrir** y confirma. Solo es necesario la primera vez. Se requiere Python 3 instalado (python.org).

### En cualquier sistema (terminal)

```bash
python main_hito3.py
python benchmark_hito3.py
```

En Mac y Linux, usa `python3` en lugar de `python` si es necesario.

Los gráficos de `main_hito3.py` se muestran uno a uno: cierra cada ventana para que aparezca el siguiente.

### Con Docker

Permite ejecutar el simulador sin instalar Python ni las dependencias. Solo requiere [Docker Desktop](https://www.docker.com/products/docker-desktop/) (o Docker Engine en Linux) en funcionamiento.

**1. Construir la imagen** (una sola vez, desde la carpeta del proyecto):

```bash
docker build -t simulador-sep .
```

**2. Ejecutar la simulación.** Los resultados se muestran en la consola y los gráficos quedan en la carpeta `resultados_main` del computador:

| Consola | Comando |
|---|---|
| Windows (CMD) | `docker run --rm -v "%cd%\resultados_main:/app/resultados_main" simulador-sep` |
| Windows (PowerShell) | `docker run --rm -v "${PWD}/resultados_main:/app/resultados_main" simulador-sep` |
| Mac / Linux | `docker run --rm -v "$(pwd)/resultados_main:/app/resultados_main" simulador-sep` |

**3. Ejecutar el benchmark** (ejemplo para CMD; cambia el montaje de la carpeta según la tabla anterior):

```bash
docker run --rm -v "%cd%\resultados_benchmark:/app/resultados_benchmark" simulador-sep python benchmark_hito3.py
```

Notas:

- Dentro del contenedor no se abren ventanas: los gráficos solo se guardan como archivos (PDF y PNG).
- Los tiempos del benchmark dentro de Docker no son comparables con los medidos directamente en el equipo, porque el contenedor corre sobre una máquina virtual. Para mediciones de rendimiento, ejecuta el benchmark sin Docker.

### Parámetros

Los parámetros se modifican en las constantes del inicio de cada archivo.

| Archivo | Constantes |
|---|---|
| `main_hito3.py` | `SEMILLA`, `CANTIDAD_NODOS`, `CANTIDAD_GENERADORES`, `NODO_REFERENCIA`, `VOLTAJE_REFERENCIA_PU`, `POTENCIA_BASE_MVA`, `CANTIDAD_LINEAS_GRAFICO` |
| `benchmark_hito3.py` | `TAMANOS_RED`, `MEDICIONES`, `SEMILLA`, `NODO_REFERENCIA`, `VOLTAJE_REFERENCIA`, `S_BASE` |

## Uso como biblioteca

```python
from Red_simulada import generar_red

sistema = generar_red(cantidad_nodos=2000, semilla=17, cantidad_generadores=200)

if sistema.verificar_conexa(1):
    despacho = sistema.despacho_economico()
    ids_nodos, voltajes = sistema.resolver_voltajes(
        nodo_ref=1, v_ref=1.0, s_base=1000.0
    )
    flujos = sistema.calcular_flujos_lineas(
        nodo_ref=1, v_ref=1.0, s_base=1000.0
    )

generador = sistema.obtener_generador("G0")
carga = sistema.obtener_carga("C0")
```

Los elementos reciben ids de la forma `G<k>` (generadores), `C<k>` (cargas) y `L<k>` (líneas).

## Modelo y simplificaciones

- La red es un grafo no dirigido: los nodos son las barras y las aristas, las líneas de transmisión.
- **Despacho:** costos lineales, un único instante de tiempo, sin rampas ni reservas, y la red se ignora (una sola barra). Los mínimos técnicos se manejan de forma voraz.
- **Flujo de potencia:** las líneas se modelan solo con su reactancia, sin resistencia, susceptancia ni transformadores. Generadores y cargas son fuentes de corriente constante, y toda la demanda se trata como potencia activa.
- **Voltajes:** con estas hipótesis `V_i = 1 + jθ_i` con `θ_i` real, por lo que `|V_i| ≥ 1` y la magnitud refleja la separación angular respecto al nodo de referencia, no una caída de tensión física.
- **Sobrecargas:** se detectan al calcular los flujos, pero no se corrigen.

## Resultados de referencia

Con `SEMILLA = 17`, 2000 nodos, 200 generadores, nodo de referencia 1, 1.0 p.u. y 1000 MVA de base, `main_hito3.py` debe entregar (para la misma versión de NumPy):

| Resultado | Valor |
|---|---|
| Líneas / cargas | 2999 / 1200 |
| Demanda total | 9591.67 MW |
| Generadores en servicio | 37 de 200 |
| Costo total | $23,804.52/h |
| Generador marginal | G87 (Eólica), 35.05 MW de 124.41 MW |
| Voltaje mínimo / máximo / promedio | 1.000000 / 1.024071 / 1.000089 p.u. |
| Flujo absoluto máximo | 488.41 MW |
| Utilización máxima | 206.81 % |
| Líneas sobrecargadas | 8 |

## Complejidad

Con `G` generadores, `C` cargas, `N` nodos y `L` líneas:

| Operación | Complejidad |
|---|---|
| Agregar y obtener elementos | O(1) |
| Ordenar generadores | O(G log G); O(1) con caché |
| Despacho económico | O(G) tras ordenar |
| Construir adyacencia / verificar conectividad | O(N + L) |
| Ensamblar Ybus | O(N² + L log N) |
| Resolver voltajes | O(N³) |
| Flujos por línea | O(N³ + L log N) |

El costo del simulador queda dominado por la resolución del sistema de ecuaciones. En el benchmark, con 2000 nodos, las operaciones sobre el grafo toman del orden de 1 ms, la construcción de Ybus unos 12 ms y la resolución de voltajes más de 200 ms. Los tiempos dependen del equipo y varían levemente entre ejecuciones.

## Limitaciones

- No se modelan pérdidas ni potencia reactiva, por lo que no se pueden representar caídas de tensión reales.
- El despacho no considera los límites de transmisión, por lo que las sobrecargas se detectan pero no se corrigen.
- Los datos son sintéticos: se muestrean de forma independiente, sin correlación espacial ni variabilidad de la generación solar o eólica.
- La matriz Ybus es densa (O(N²) en memoria, unos 64 MB con 2000 nodos). Para redes mucho mayores convendría usar matrices dispersas.

## Control de versiones

El desarrollo se organizó en Git con una rama principal y ramas de desarrollo por hito, integradas mediante *merge*.
