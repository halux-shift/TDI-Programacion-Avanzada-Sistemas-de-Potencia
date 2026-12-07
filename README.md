# Simulador de Sistemas de Potencia

Proyecto semestral del curso de Programación Avanzada, Departamento de Ingeniería Eléctrica, Universidad de Chile.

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
├── main_hito3.py             # Ejemplo de uso: simulación completa y gráficos principales
├── benchmark_hito3.py        # Benchmark de rendimiento computacional con tamaños de red de [250, 500, 1000, 1500, 2000]
├── ejecutar_main.bat         # Ejecuta main_hito3.py (Windows)
├── ejecutar_benchmark.bat    # Ejecuta benchmark_hito3.py (Windows)
├── requirements.txt          # Dependencias necesarias para ejecutar el simulador
└── README.md                 # Instrucciones del simulador
```

Al ejecutar los programas se crean dos carpetas con los resultados:

- `resultados_main/`: cinco gráficos en PDF y PNG (despacho, balance, perfil de voltaje, flujos y utilización de líneas).
- `resultados_benchmark/`: `mediciones.csv`, `resumen.csv` y un gráfico por operación en función del tiempo (adyacencia, conectividad, Ybus y voltajes) en PDF y PNG.

## Requisitos e instalación

- Python 3.8 o superior.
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

Descargar todos los archivos `.py` y `.bat`. Hacer doble clic en el archivo `.bat` que quieras ejecutar, ubicado en la misma carpeta que los demás:

- `ejecutar_main.bat`: simulación completa y gráficos.
- `ejecutar_benchmark.bat`: benchmark de rendimiento (puede tardar unos minutos).

La ventana queda abierta al terminar para que puedas leer los resultados.

### En cualquier sistema (terminal)

```bash
python main_hito3.py
python benchmark_hito3.py
```

En Mac y Linux, usa `python3` en lugar de `python` si es necesario.

Los gráficos de `main_hito3.py` se muestran uno a uno: cierra cada ventana para que aparezca el siguiente.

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