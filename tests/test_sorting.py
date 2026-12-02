import random

import pytest

from visualizador.sorting import ALGORITMOS


def correr(funcion, datos):
    for _ in funcion(datos):
        pass
    return datos


@pytest.mark.parametrize("nombre", list(ALGORITMOS))
def test_ordena_listas_aleatorias(nombre):
    random.seed(7)
    for n in (0, 1, 2, 10, 80):
        datos = random.sample(range(1000), n)
        assert correr(ALGORITMOS[nombre], list(datos)) == sorted(datos)


@pytest.mark.parametrize("nombre", list(ALGORITMOS))
def test_con_repetidos(nombre):
    datos = [3, 1, 3, 3, 2, 1, 2, 3, 1]
    assert correr(ALGORITMOS[nombre], list(datos)) == sorted(datos)


@pytest.mark.parametrize("nombre", list(ALGORITMOS))
def test_ya_ordenada_e_inversa(nombre):
    asc = list(range(50))
    assert correr(ALGORITMOS[nombre], list(asc)) == asc
    assert correr(ALGORITMOS[nombre], asc[::-1]) == asc


@pytest.mark.parametrize("nombre", list(ALGORITMOS))
def test_cada_paso_devuelve_indices_validos(nombre):
    datos = random.Random(1).sample(range(100), 30)
    for paso in ALGORITMOS[nombre](datos):
        assert all(0 <= i < 30 for i in paso)
