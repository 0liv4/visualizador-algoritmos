"""Prueba de humo: que las vistas se dibujan y avanzan sin abrir ventana."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from visualizador.ui import ALTO, ANCHO, Fuentes, VistaCamino, VistaOrdenacion


def tecla(vista, k):
    vista.evento(pygame.event.Event(pygame.KEYDOWN, key=k))


def test_vistas_se_ejecutan_hasta_terminar():
    pygame.init()
    pantalla = pygame.Surface((ANCHO, ALTO))
    fuentes = Fuentes()

    orden = VistaOrdenacion(fuentes)
    tecla(orden, pygame.K_4)
    tecla(orden, pygame.K_SPACE)
    for _ in range(2000):
        orden.actualizar(1 / 60)
        orden.dibujar(pantalla)
    assert orden.terminado
    assert orden.datos == sorted(orden.datos)

    caminos = VistaCamino(fuentes)
    tecla(caminos, pygame.K_SPACE)
    for _ in range(2000):
        caminos.actualizar(1 / 60)
        caminos.dibujar(pantalla)
    assert caminos.resultado == "camino"
    pygame.quit()
