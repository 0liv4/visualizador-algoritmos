import random

import pytest

from visualizador.pathfinding import PRIORIDADES, buscar, vecinos

FILAS, COLS = 15, 20


def resolver(inicio, meta, muros, algoritmo):
    """Devuelve (camino o None, celdas exploradas)."""
    exploradas = 0
    for tipo, dato in buscar(inicio, meta, FILAS, COLS, muros, algoritmo):
        if tipo == "cerrada":
            exploradas += 1
        elif tipo == "camino":
            return dato, exploradas
        elif tipo == "sin_camino":
            return None, exploradas
    raise AssertionError("el generador terminó sin dar resultado")


def muros_aleatorios(semilla, inicio, meta, densidad=0.3):
    azar = random.Random(semilla)
    return {
        (f, c)
        for f in range(FILAS)
        for c in range(COLS)
        if (f, c) not in (inicio, meta) and azar.random() < densidad
    }


def camino_valido(camino, inicio, meta, muros):
    assert camino[0] == inicio and camino[-1] == meta
    assert not any(c in muros for c in camino)
    for a, b in zip(camino, camino[1:]):
        assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1


@pytest.mark.parametrize("algoritmo", list(PRIORIDADES))
def test_sin_muros_camino_recto(algoritmo):
    camino, _ = resolver((3, 2), (3, 12), set(), algoritmo)
    camino_valido(camino, (3, 2), (3, 12), set())
    assert len(camino) == 11


@pytest.mark.parametrize("algoritmo", list(PRIORIDADES))
def test_camino_con_muros_es_valido(algoritmo):
    inicio, meta = (0, 0), (FILAS - 1, COLS - 1)
    for semilla in range(20):
        muros = muros_aleatorios(semilla, inicio, meta)
        camino, _ = resolver(inicio, meta, muros, algoritmo)
        if camino:
            camino_valido(camino, inicio, meta, muros)


def test_astar_y_bfs_dan_la_misma_longitud():
    inicio, meta = (0, 0), (FILAS - 1, COLS - 1)
    comparados = 0
    for semilla in range(40):
        muros = muros_aleatorios(semilla, inicio, meta)
        bfs, _ = resolver(inicio, meta, muros, "bfs")
        astar, _ = resolver(inicio, meta, muros, "astar")
        assert (bfs is None) == (astar is None)
        if bfs:
            assert len(bfs) == len(astar)
            comparados += 1
    assert comparados > 5  # que el test no pase vacío


def test_astar_explora_menos_que_bfs():
    inicio, meta = (7, 1), (7, 18)
    _, exploradas_bfs = resolver(inicio, meta, set(), "bfs")
    _, exploradas_astar = resolver(inicio, meta, set(), "astar")
    assert exploradas_astar < exploradas_bfs


@pytest.mark.parametrize("algoritmo", list(PRIORIDADES))
def test_meta_encerrada_no_tiene_camino(algoritmo):
    meta = (5, 5)
    muros = {(4, 5), (6, 5), (5, 4), (5, 6)}
    camino, _ = resolver((0, 0), meta, muros, algoritmo)
    assert camino is None


def test_vecinos_respeta_bordes_y_muros():
    assert set(vecinos((0, 0), FILAS, COLS, set())) == {(1, 0), (0, 1)}
    assert set(vecinos((1, 1), FILAS, COLS, {(0, 1)})) == {(2, 1), (1, 0), (1, 2)}
