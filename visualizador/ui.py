"""Interfaz con pygame. Aquí solo hay dibujo y controles, la lógica está en
sorting.py y pathfinding.py."""
import random

import pygame

from . import pathfinding, sorting

ANCHO, ALTO = 960, 640
HUD = 84  # alto del panel de texto de abajo
FPS = 60

FONDO = (18, 20, 28)
PANEL = (26, 29, 40)
TEXTO = (224, 228, 240)
APAGADO = (122, 128, 148)
BARRA = (92, 120, 200)
ACTIVO = (255, 150, 60)
OK = (80, 210, 140)
MURO = (58, 64, 88)
LINEA = (28, 31, 43)
ABIERTA = (70, 190, 210)
CERRADA = (52, 72, 130)
CAMINO = (250, 214, 80)
INICIO = (80, 210, 140)
META = (240, 90, 100)


class Fuentes:
    def __init__(self):
        nombres = "menlo,consolas,dejavusansmono,couriernew"
        self.grande = pygame.font.SysFont(nombres, 22, bold=True)
        self.normal = pygame.font.SysFont(nombres, 14)


def dibujar_hud(pantalla, fuentes, titulo, estado, ayuda):
    y = ALTO - HUD
    pygame.draw.rect(pantalla, PANEL, (0, y, ANCHO, HUD))
    pantalla.blit(fuentes.grande.render(titulo, True, TEXTO), (20, y + 10))
    pantalla.blit(fuentes.normal.render(estado, True, APAGADO), (20, y + 40))
    pantalla.blit(fuentes.normal.render(ayuda, True, APAGADO), (20, y + 60))


class VistaOrdenacion:
    N = 80
    VELOCIDADES = [1, 2, 5, 10, 25, 60]

    def __init__(self, fuentes):
        self.fuentes = fuentes
        self.nombres = list(sorting.ALGORITMOS)
        self.algoritmo = 0
        self.velocidad = 2
        self.barajar()

    def barajar(self):
        self.original = list(range(1, self.N + 1))
        random.shuffle(self.original)
        self.reiniciar()

    def reiniciar(self):
        """Vuelve a la lista desordenada de antes para comparar algoritmos."""
        self.datos = list(self.original)
        self.gen = None
        self.activos = ()
        self.pasos = 0
        self.tiempo = 0.0
        self.barrido = 0  # para la animación verde final
        self.corriendo = False
        self.terminado = False

    def evento(self, e):
        if e.type != pygame.KEYDOWN:
            return
        if pygame.K_1 <= e.key < pygame.K_1 + len(self.nombres):
            self.algoritmo = e.key - pygame.K_1
            self.reiniciar()
        elif e.key == pygame.K_r:
            self.barajar()
        elif e.key == pygame.K_SPACE:
            if self.terminado:
                self.reiniciar()
            if self.gen is None:
                funcion = sorting.ALGORITMOS[self.nombres[self.algoritmo]]
                self.gen = funcion(self.datos)
            self.corriendo = not self.corriendo
        elif e.key == pygame.K_UP:
            self.velocidad = min(self.velocidad + 1, len(self.VELOCIDADES) - 1)
        elif e.key == pygame.K_DOWN:
            self.velocidad = max(self.velocidad - 1, 0)

    def actualizar(self, dt):
        if self.corriendo:
            self.tiempo += dt
            for _ in range(self.VELOCIDADES[self.velocidad]):
                try:
                    self.activos = next(self.gen)
                    self.pasos += 1
                except StopIteration:
                    self.activos = ()
                    self.corriendo = False
                    self.terminado = True
                    break
        elif self.terminado and self.barrido < len(self.datos):
            self.barrido += 2

    def dibujar(self, pantalla):
        pantalla.fill(FONDO)
        n = len(self.datos)
        zona = ALTO - HUD - 30
        base = ALTO - HUD - 10
        ancho = (ANCHO - 40) / n
        for i, valor in enumerate(self.datos):
            alto = int(valor / n * zona)
            if i < self.barrido:
                color = OK
            elif i in self.activos:
                color = ACTIVO
            else:
                color = BARRA
            x = 20 + int(i * ancho)
            pygame.draw.rect(pantalla, color, (x, base - alto, max(1, int(ancho) - 1), alto))

        nombre = self.nombres[self.algoritmo]
        estado = f"pasos: {self.pasos}   tiempo: {self.tiempo:.1f}s   velocidad: {self.velocidad + 1}/{len(self.VELOCIDADES)}"
        if self.terminado:
            estado += "   (ordenado)"
        ayuda = "1-4 algoritmo | ESPACIO empezar/pausa | R barajar | ARRIBA/ABAJO velocidad | TAB caminos"
        dibujar_hud(pantalla, self.fuentes, f"Ordenación: {nombre}", estado, ayuda)


class VistaCamino:
    CELDA = 20
    COLS = ANCHO // CELDA
    FILAS = (ALTO - HUD) // CELDA
    VELOCIDADES = [1, 2, 4, 8, 16, 32]
    CLAVES = list(pathfinding.PRIORIDADES)

    def __init__(self, fuentes):
        self.fuentes = fuentes
        self.algoritmo = self.CLAVES.index("astar")
        self.velocidad = 2
        self.muros = set()
        self.inicio = (self.FILAS // 2, 5)
        self.meta = (self.FILAS // 2, self.COLS - 6)
        self.limpiar_busqueda()

    def limpiar_busqueda(self):
        self.gen = None
        self.abiertas = set()
        self.cerradas = set()
        self.camino = []
        self.camino_visible = 0
        self.pasos = 0
        self.tiempo = 0.0
        self.corriendo = False
        self.resultado = None  # None / "camino" / "sin_camino"

    def celda_en(self, pos):
        c, f = pos[0] // self.CELDA, pos[1] // self.CELDA
        if 0 <= f < self.FILAS and 0 <= c < self.COLS:
            return (f, c)
        return None

    def muros_aleatorios(self, densidad=0.28):
        self.limpiar_busqueda()
        self.muros = set()
        for f in range(self.FILAS):
            for c in range(self.COLS):
                celda = (f, c)
                if celda not in (self.inicio, self.meta) and random.random() < densidad:
                    self.muros.add(celda)

    def evento(self, e):
        if e.type != pygame.KEYDOWN:
            return
        if pygame.K_1 <= e.key < pygame.K_1 + len(self.CLAVES):
            self.algoritmo = e.key - pygame.K_1
            self.limpiar_busqueda()
        elif e.key == pygame.K_SPACE:
            if self.resultado is not None:
                self.limpiar_busqueda()
            if self.gen is None:
                self.gen = pathfinding.buscar(
                    self.inicio, self.meta, self.FILAS, self.COLS,
                    self.muros, self.CLAVES[self.algoritmo])
            self.corriendo = not self.corriendo
        elif e.key == pygame.K_r:
            self.limpiar_busqueda()
        elif e.key == pygame.K_c:
            self.muros.clear()
            self.limpiar_busqueda()
        elif e.key == pygame.K_m:
            self.muros_aleatorios()
        elif e.key in (pygame.K_s, pygame.K_g):
            celda = self.celda_en(pygame.mouse.get_pos())
            otra = self.meta if e.key == pygame.K_s else self.inicio
            if celda and celda not in self.muros and celda != otra:
                if e.key == pygame.K_s:
                    self.inicio = celda
                else:
                    self.meta = celda
                self.limpiar_busqueda()
        elif e.key == pygame.K_UP:
            self.velocidad = min(self.velocidad + 1, len(self.VELOCIDADES) - 1)
        elif e.key == pygame.K_DOWN:
            self.velocidad = max(self.velocidad - 1, 0)

    def pintar_muros(self):
        izq, _, der = pygame.mouse.get_pressed()
        if not (izq or der):
            return
        celda = self.celda_en(pygame.mouse.get_pos())
        if celda is None or celda in (self.inicio, self.meta):
            return
        if izq and celda not in self.muros:
            self.muros.add(celda)
            self.limpiar_busqueda()
        elif der and celda in self.muros:
            self.muros.discard(celda)
            self.limpiar_busqueda()

    def actualizar(self, dt):
        self.pintar_muros()
        if self.corriendo:
            self.tiempo += dt
            for _ in range(self.VELOCIDADES[self.velocidad]):
                try:
                    tipo, dato = next(self.gen)
                except StopIteration:
                    self.corriendo = False
                    break
                self.pasos += 1
                if tipo == "abierta":
                    self.abiertas.add(dato)
                elif tipo == "cerrada":
                    self.cerradas.add(dato)
                elif tipo == "camino":
                    self.camino = dato
                    self.resultado = "camino"
                    self.corriendo = False
                    break
                elif tipo == "sin_camino":
                    self.resultado = "sin_camino"
                    self.corriendo = False
                    break
        if self.camino_visible < len(self.camino):
            self.camino_visible += 1

    def _rect(self, celda):
        f, c = celda
        t = self.CELDA
        return (c * t + 1, f * t + 1, t - 1, t - 1)

    def dibujar(self, pantalla):
        pantalla.fill(LINEA)
        # fondo de la cuadrícula: un rectángulo por celda deja la rejilla sola
        pygame.draw.rect(pantalla, FONDO, (0, 0, ANCHO, self.FILAS * self.CELDA))
        for f in range(self.FILAS):
            for c in range(self.COLS):
                pygame.draw.rect(pantalla, (22, 25, 35), self._rect((f, c)))
        for celda in self.cerradas:
            pygame.draw.rect(pantalla, CERRADA, self._rect(celda))
        for celda in self.abiertas - self.cerradas:
            pygame.draw.rect(pantalla, ABIERTA, self._rect(celda))
        for celda in self.muros:
            pygame.draw.rect(pantalla, MURO, self._rect(celda))
        for celda in self.camino[:self.camino_visible]:
            pygame.draw.rect(pantalla, CAMINO, self._rect(celda))
        pygame.draw.rect(pantalla, INICIO, self._rect(self.inicio))
        pygame.draw.rect(pantalla, META, self._rect(self.meta))

        clave = self.CLAVES[self.algoritmo]
        estado = f"pasos: {self.pasos}   tiempo: {self.tiempo:.1f}s   velocidad: {self.velocidad + 1}/{len(self.VELOCIDADES)}"
        if self.resultado == "camino":
            estado += f"   camino: {len(self.camino)} casillas, exploradas: {len(self.cerradas)}"
        elif self.resultado == "sin_camino":
            estado += "   no hay camino"
        ayuda = "clic izq. muro | clic der. borrar | S inicio | G meta | M azar | C limpiar | 1-3 algoritmo | TAB ordenar"
        dibujar_hud(pantalla, self.fuentes, f"Caminos: {pathfinding.NOMBRES[clave]}", estado, ayuda)


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Visualizador de algoritmos")
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        self.reloj = pygame.time.Clock()
        fuentes = Fuentes()
        self.vistas = [VistaOrdenacion(fuentes), VistaCamino(fuentes)]
        self.actual = 0

    def ejecutar(self):
        while True:
            dt = self.reloj.tick(FPS) / 1000
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    return
                if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                    return
                if e.type == pygame.KEYDOWN and e.key == pygame.K_TAB:
                    self.actual = 1 - self.actual
                else:
                    self.vistas[self.actual].evento(e)
            vista = self.vistas[self.actual]
            vista.actualizar(dt)
            vista.dibujar(self.pantalla)
            pygame.display.flip()
