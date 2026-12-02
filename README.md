# Visualizador de algoritmos

Programa en Python con pygame que muestra, paso a paso y animado, cómo trabajan
algunos algoritmos clásicos. Tiene dos modos:

- **Ordenación**: burbuja, inserción, merge sort y quicksort sobre 80 barras.
- **Búsqueda de caminos**: BFS, voraz y A\* sobre una cuadrícula en la que dibujas los muros.

![Ordenación](assets/ordenacion.gif)
![Caminos](assets/caminos.gif)

## Cómo ejecutarlo

Probado con Python 3.14.

```bash
python -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Controles

Con **TAB** cambias entre los dos modos y con **ESC** sales.

| Tecla / ratón | Ordenación | Caminos |
|---|---|---|
| `1`-`4` / `1`-`3` | elegir algoritmo | elegir algoritmo |
| `ESPACIO` | empezar o pausar | empezar o pausar |
| `ARRIBA` / `ABAJO` | velocidad | velocidad |
| `R` | barajar de nuevo | borrar la búsqueda |
| clic izquierdo / derecho | - | poner / quitar muros |
| `S` / `G` | - | mover inicio / meta a donde esté el ratón |
| `M` | - | muros al azar |
| `C` | - | limpiar todo |

Si cambias de algoritmo en ordenación, la lista vuelve al mismo desorden de
antes, así puedes comparar dos algoritmos con los mismos datos.

## Cómo está hecho

```
visualizador/
  sorting.py       algoritmos de ordenación
  pathfinding.py   BFS, voraz y A*
  ui.py            pygame: dibujo y controles
main.py
tests/
scripts/grabar_gif.py
```

La idea principal es que **cada algoritmo es un generador**. En vez de ordenar
la lista de golpe, hace un `yield` cada vez que compara o mueve algo, y la
interfaz le pide unos cuantos pasos por fotograma. Así el algoritmo no sabe
nada de pygame y la velocidad de la animación se controla desde fuera.

En `pathfinding.py` los tres algoritmos comparten el mismo bucle. Lo único que
cambia es cómo puntúan cada casilla (`g` = pasos desde el inicio, `h` = distancia
estimada a la meta):

| Algoritmo | Prioridad | Resultado |
|---|---|---|
| BFS | `g` | camino más corto, explora mucho |
| Voraz | `h` | rápido, pero puede dar un camino más largo |
| A\* | `g + h` | camino más corto, explorando menos que BFS |

La heurística es la distancia Manhattan, que es la adecuada para moverse solo en
4 direcciones.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Comprueban que todos los algoritmos ordenan bien (listas vacías, con repetidos,
ya ordenadas e inversas), que los caminos son válidos, que A\* y BFS dan la misma
longitud, que A\* explora menos casillas y que una meta encerrada no tiene camino.
También hay una prueba de humo que ejecuta la interfaz sin abrir ventana.

Los GIF de arriba se generan con `python scripts/grabar_gif.py`.

## Cosas que mejoraría

- Dijkstra con casillas de distinto coste (barro, agua), porque con coste uniforme es igual que BFS.
- Permitir movimiento en diagonal.
- Poder elegir el número de barras y más algoritmos (heap sort, shell sort).
