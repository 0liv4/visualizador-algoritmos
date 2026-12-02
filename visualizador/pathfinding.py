"""Búsqueda de caminos en una cuadrícula (movimiento en 4 direcciones).

`buscar` es un generador: va soltando eventos mientras explora y el último es
el camino encontrado (o que no hay camino). Los eventos son tuplas
(tipo, dato):

    ("abierta", celda)    la celda se mete en la frontera
    ("cerrada", celda)    la celda se explora (sale de la frontera)
    ("camino", [celdas])  camino final de inicio a meta
    ("sin_camino", None)  la meta es inalcanzable
"""
import heapq
from itertools import count


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def vecinos(celda, filas, cols, muros):
    f, c = celda
    for df, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nf, nc = f + df, c + dc
        if 0 <= nf < filas and 0 <= nc < cols and (nf, nc) not in muros:
            yield (nf, nc)


# La única diferencia entre los tres algoritmos es cómo puntúan una celda:
#   g = pasos desde el inicio, h = distancia estimada hasta la meta.
# Con empate gana la que entró antes en la cola, por eso "bfs" explora por capas.
PRIORIDADES = {
    "bfs": lambda g, h: g,
    "voraz": lambda g, h: h,
    "astar": lambda g, h: g + h,
}

NOMBRES = {
    "bfs": "BFS",
    "voraz": "Voraz (greedy)",
    "astar": "A*",
}


def _reconstruir(padre, meta):
    camino = []
    actual = meta
    while actual is not None:
        camino.append(actual)
        actual = padre[actual]
    camino.reverse()
    return camino


def buscar(inicio, meta, filas, cols, muros, algoritmo="astar"):
    prioridad = PRIORIDADES[algoritmo]
    desempate = count()

    g = {inicio: 0}
    padre = {inicio: None}
    cerradas = set()
    cola = [(0, next(desempate), inicio)]

    while cola:
        _, _, actual = heapq.heappop(cola)
        if actual in cerradas:
            continue  # entrada vieja, ya la habíamos explorado con mejor coste
        cerradas.add(actual)
        yield ("cerrada", actual)

        if actual == meta:
            yield ("camino", _reconstruir(padre, meta))
            return

        for v in vecinos(actual, filas, cols, muros):
            nuevo_g = g[actual] + 1
            if v not in g or nuevo_g < g[v]:
                g[v] = nuevo_g
                padre[v] = actual
                p = prioridad(nuevo_g, manhattan(v, meta))
                heapq.heappush(cola, (p, next(desempate), v))
                yield ("abierta", v)

    yield ("sin_camino", None)
