"""Genera los GIF del README sin abrir ventana (usa el driver 'dummy' de SDL).

    python scripts/grabar_gif.py
"""
import os
import random
import sys
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame
from PIL import Image

from visualizador import ui
from visualizador.ui import ALTO, ANCHO, Fuentes, VistaCamino, VistaOrdenacion

SALIDA = Path(__file__).resolve().parent.parent / "assets"
ESCALA = 0.6


def captura(pantalla):
    img = Image.frombytes("RGB", (ANCHO, ALTO), pygame.image.tobytes(pantalla, "RGB"))
    return img.resize((int(ANCHO * ESCALA), int(ALTO * ESCALA)), Image.LANCZOS)


def guardar(frames, nombre, ms=40):
    ruta = SALIDA / nombre
    # una sola paleta para todos los frames, si no Pillow mezcla paletas y los
    # colores pequeños (inicio/meta) se desfiguran
    w, h = frames[0].size
    muestra = Image.new("RGB", (w, h * 4 + 60))
    for k, f in enumerate([frames[0], frames[len(frames) // 3], frames[2 * len(frames) // 3], frames[-1]]):
        muestra.paste(f, (0, k * h))
    # bloques con los colores exactos de la interfaz, para que ninguno se pierda
    colores = [v for n, v in vars(ui).items() if n.isupper() and isinstance(v, tuple) and len(v) == 3]
    colores.append((22, 25, 35))
    for k, color in enumerate(colores):
        muestra.paste(Image.new("RGB", (40, 40), color), (k * 40, h * 4))
    paleta = muestra.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = [f.quantize(palette=paleta, dither=Image.Dither.NONE) for f in frames]
    pal[0].save(ruta, save_all=True, append_images=pal[1:], duration=ms, loop=0)
    print(f"{ruta.name}: {len(frames)} frames, {ruta.stat().st_size / 1024:.0f} KB")


def tecla(vista, k):
    vista.evento(pygame.event.Event(pygame.KEYDOWN, key=k))


def grabar_ordenacion(pantalla, fuentes):
    random.seed(3)
    vista = VistaOrdenacion(fuentes)
    tecla(vista, pygame.K_4)  # quicksort
    tecla(vista, pygame.K_SPACE)
    vista.velocidad = 1
    vista.dibujar(pantalla)
    frames = [captura(pantalla)]
    fotograma = 0
    while not (vista.terminado and vista.barrido >= len(vista.datos)):
        vista.actualizar(1 / 25)
        fotograma += 1
        if fotograma % 2 == 0:
            vista.dibujar(pantalla)
            frames.append(captura(pantalla))
    frames += [frames[-1]] * 20
    guardar(frames, "ordenacion.gif")


def grabar_caminos(pantalla, fuentes):
    random.seed(11)
    vista = VistaCamino(fuentes)
    vista.muros_aleatorios(0.27)
    vista.velocidad = 2
    tecla(vista, pygame.K_SPACE)
    frames = []
    fotograma = 0
    while True:
        vista.actualizar(1 / 25)
        fotograma += 1
        if fotograma % 2 == 0:
            vista.dibujar(pantalla)
            frames.append(captura(pantalla))
        if vista.resultado and vista.camino_visible >= len(vista.camino):
            break
        if fotograma > 3000:
            break
    frames += [frames[-1]] * 20
    guardar(frames, "caminos.gif")
    print("resultado:", vista.resultado, "| camino:", len(vista.camino))


if __name__ == "__main__":
    pygame.init()
    pantalla = pygame.Surface((ANCHO, ALTO))
    fuentes = Fuentes()
    grabar_ordenacion(pantalla, fuentes)
    grabar_caminos(pantalla, fuentes)
