#!/usr/bin/env python3
"""
Proyecto 1: esquivar con movimiento en 8 direcciones + registro de datos,
con Red neuronal multicapa (MLPClassifier) y Árbol de decisión
(DecisionTreeClassifier).

Teclas del menú:
  M manual (borra dataset) | T entrenar red y árbol | R/D elegir modelo del auto
  A auto | G gráfica 2D | H gráfica 3D | C exportar CSV | F fullscreen | Q salir
"""

from __future__ import annotations

import csv
import math
import os
import random
from dataclasses import asdict, dataclass
from typing import Dict, List, Optional, Tuple

import pygame
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

import matplotlib

try:
    matplotlib.use("TkAgg")
except Exception:
    pass
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401, activa 3D en matplotlib

# Modo interactivo para que las ventanas de gráficas no bloqueen el juego
plt.ion()

BASE_W, BASE_H = 1280, 800
WINDOW_FRACTION = 0.90
N_PELOTAS = 2  # 1, 2 o 3 pelotas
CSV_NAME = "datos_esquivar.csv"

ACCION_QUIETO = 0
ACCION_ARR = 1
ACCION_ABA = 2
ACCION_IZQ = 3
ACCION_DER = 4
ACCION_ARR_IZQ = 5
ACCION_ARR_DER = 6
ACCION_ABA_IZQ = 7
ACCION_ABA_DER = 8

ACCION_NOMBRES = {
    ACCION_QUIETO: "quieto",
    ACCION_ARR: "arriba",
    ACCION_ABA: "abajo",
    ACCION_IZQ: "izq",
    ACCION_DER: "der",
    ACCION_ARR_IZQ: "arr-izq",
    ACCION_ARR_DER: "arr-der",
    ACCION_ABA_IZQ: "aba-izq",
    ACCION_ABA_DER: "aba-der",
}


def dirs_a_accion(dx: int, dy: int) -> int:
    return {
        (0, 0): ACCION_QUIETO,
        (0, -1): ACCION_ARR,
        (0, 1): ACCION_ABA,
        (-1, 0): ACCION_IZQ,
        (1, 0): ACCION_DER,
        (-1, -1): ACCION_ARR_IZQ,
        (1, -1): ACCION_ARR_DER,
        (-1, 1): ACCION_ABA_IZQ,
        (1, 1): ACCION_ABA_DER,
    }.get((dx, dy), ACCION_QUIETO)


def accion_a_dirs(accion: int) -> Tuple[int, int]:
    return {
        ACCION_QUIETO: (0, 0),
        ACCION_ARR: (0, -1),
        ACCION_ABA: (0, 1),
        ACCION_IZQ: (-1, 0),
        ACCION_DER: (1, 0),
        ACCION_ARR_IZQ: (-1, -1),
        ACCION_ARR_DER: (1, -1),
        ACCION_ABA_IZQ: (-1, 1),
        ACCION_ABA_DER: (1, 1),
    }.get(accion, (0, 0))


def tamano_ventana() -> Tuple[int, int]:
    pygame.display.init()
    info = pygame.display.Info()
    sw = info.current_w or BASE_W
    sh = info.current_h or BASE_H
    w = min(max(BASE_W, int(sw * WINDOW_FRACTION)), max(640, sw - 40))
    h = min(max(BASE_H, int(sh * WINDOW_FRACTION)), max(480, sh - 80))
    return w, h


@dataclass
class Sample:
    ball1_dx: float
    ball1_dy: float
    ball1_vx: float
    ball1_vy: float
    ball2_dx: float
    ball2_dy: float
    ball2_vx: float
    ball2_vy: float
    ball3_dx: float
    ball3_dy: float
    ball3_vx: float
    ball3_vy: float
    chase_dx: float
    chase_dy: float
    player_x: float
    player_y: float
    move_dx: int
    move_dy: int
    accion: int


FEATURE_NAMES = [
    "ball1_dx",
    "ball1_dy",
    "ball1_vx",
    "ball1_vy",
    "ball2_dx",
    "ball2_dy",
    "ball2_vx",
    "ball2_vy",
    "ball3_dx",
    "ball3_dy",
    "ball3_vx",
    "ball3_vy",
    "chase_dx",
    "chase_dy",
    "player_x",
    "player_y",
    "move_dx",
    "move_dy",
    "accion",
]

# Entradas (X) del modelo: solo las pelotas que existen + perseguidor + posición.
# move_dx, move_dy y accion son la RESPUESTA, no van como entradas.
COLUMNAS_ENTRADA = (
    [f"ball{i}_{c}" for i in range(1, N_PELOTAS + 1) for c in ("dx", "dy", "vx", "vy")]
    + ["chase_dx", "chase_dy", "player_x", "player_y"]
)


@dataclass
class Pelota:
    rect: pygame.Rect
    vx: float
    vy: float


@dataclass
class Perseguidor:
    x: float
    y: float
    radio: float
    velocidad: float

    def hitbox(self) -> pygame.Rect:
        r = int(self.radio)
        return pygame.Rect(int(self.x) - r, int(self.y) - r, r * 2, r * 2)


class Juego:
    def __init__(self) -> None:
        pygame.init()
        self.w, self.h = tamano_ventana()
        self._ventana = (self.w, self.h)
        self.pantalla = pygame.display.set_mode(self._ventana)
        pygame.display.set_caption("Esquivar pelotas")
        self._fullscreen = False

        self.BLANCO = (255, 255, 255)
        self.NEGRO = (0, 0, 0)
        self.GRIS = (200, 200, 200)
        self.AMARILLO = (255, 220, 120)

        self.scale = max(1.0, min(self.w / BASE_W, self.h / BASE_H) * 1.15)
        self.speed = max(3, int(6 * self.scale))
        self.player_size = (int(36 * self.scale), int(52 * self.scale))
        self.ball_size = (int(22 * self.scale), int(22 * self.scale))

        self.fuente = pygame.font.SysFont("Arial", int(24 * self.scale))
        self.fuente_chica = pygame.font.SysFont("Arial", int(18 * self.scale))
        self._cargar_assets()

        self.corriendo = True
        self.modo_auto = False
        self.datos: List[Sample] = []
        self.colisiones = 0
        self.frames_vivos = 0
        self.frame_i = 0
        self.frame_tick = 0

        # Modelos: "red" (MLPClassifier) y "arbol" (DecisionTreeClassifier)
        self.modelos: Dict[str, object] = {}
        self.scaler: Optional[StandardScaler] = None  # solo lo usa la red
        self.clase_unica: Optional[int] = None  # si los datos tienen una sola acción
        self.modelo_elegido = "red"
        self.modelo_entrenado = False
        self.ultima_accion: Optional[int] = None
        # Comparación en modo AUTO: golpes y frames jugados por cada modelo
        self.stats_auto: Dict[str, Dict[str, int]] = {
            "red": {"golpes": 0, "frames": 0},
            "arbol": {"golpes": 0, "frames": 0},
        }

        self.jugador = pygame.Rect(0, 0, *self.player_size)
        self.pelotas: List[Pelota] = []
        self.perseguidor: Optional[Perseguidor] = None
        self._reset()

    def _cargar_assets(self) -> None:
        def load(path: str, size: Tuple[int, int], color=(180, 180, 180)) -> pygame.Surface:
            try:
                img = pygame.image.load(path).convert_alpha()
                return pygame.transform.smoothscale(img, size)
            except Exception:
                s = pygame.Surface(size, pygame.SRCALPHA)
                s.fill((*color, 255))
                return s

        base = os.path.dirname(os.path.abspath(__file__))
        sp = os.path.join(base, "assets", "sprites")
        gm = os.path.join(base, "assets", "game")
        self.frames = [
            load(os.path.join(sp, f"mono_frame_{i}.png"), self.player_size) for i in (1, 2, 3, 4)
        ]
        self.ball_img = load(os.path.join(sp, "purple_ball.png"), self.ball_size, (160, 100, 255))
        self.ball_img2 = self.ball_img.copy()
        self.ball_img2.fill((255, 120, 40, 80), special_flags=pygame.BLEND_RGBA_ADD)
        self.fondo = load(os.path.join(gm, "fondo2.png"), (self.w, self.h), (30, 35, 50))

    def _reset(self) -> None:
        self.jugador.center = (self.w // 2, self.h // 2)
        self.frames_vivos = 0
        self.pelotas.clear()
        for i in range(N_PELOTAS):
            side = -1 if i % 2 == 0 else 1
            x = int(self.w * 0.1) if side < 0 else int(self.w * 0.9)
            y = random.randint(40, self.h - 40)
            vx = random.uniform(3.5, 7.5) * self.scale * side
            vy = random.uniform(-5.0, 5.0) * self.scale
            if abs(vy) < 1.5 * self.scale:
                vy = 2.5 * self.scale * (1 if i % 2 == 0 else -1)
            self.pelotas.append(Pelota(pygame.Rect(x, y, *self.ball_size), vx, vy))

        ang = random.uniform(0, math.tau)
        dist = min(self.w, self.h) * 0.35
        self.perseguidor = Perseguidor(
            x=self.w / 2 + math.cos(ang) * dist,
            y=self.h / 2 + math.sin(ang) * dist,
            radio=28 * self.scale,
            velocidad=2.8 * self.scale,
        )

    # ---- movimiento ----
    def _dir_teclado(self, keys) -> Tuple[int, int]:
        dx = dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += 1
        return max(-1, min(1, dx)), max(-1, min(1, dy))

    def _mover_jugador(self, dx: int, dy: int) -> None:
        self.jugador.x += dx * self.speed
        self.jugador.y += dy * self.speed
        self.jugador.clamp_ip(self.pantalla.get_rect())

    def _mover_pelotas(self) -> None:
        for p in self.pelotas:
            p.rect.x += int(p.vx)
            p.rect.y += int(p.vy)
            if p.rect.left <= 0 or p.rect.right >= self.w:
                p.vx *= -1
                p.rect.x = max(0, min(p.rect.x, self.w - p.rect.w))
            if p.rect.top <= 0 or p.rect.bottom >= self.h:
                p.vy *= -1
                p.rect.y = max(0, min(p.rect.y, self.h - p.rect.h))

    def _mover_perseguidor(self) -> None:
        assert self.perseguidor is not None
        dx = self.jugador.centerx - self.perseguidor.x
        dy = self.jugador.centery - self.perseguidor.y
        dist = math.hypot(dx, dy) or 1.0
        self.perseguidor.x += self.perseguidor.velocidad * dx / dist
        self.perseguidor.y += self.perseguidor.velocidad * dy / dist
        r = self.perseguidor.radio
        self.perseguidor.x = max(r, min(self.w - r, self.perseguidor.x))
        self.perseguidor.y = max(r, min(self.h - r, self.perseguidor.y))

    def _colision(self) -> bool:
        assert self.perseguidor is not None
        if self.jugador.colliderect(self.perseguidor.hitbox()):
            return True
        return any(self.jugador.colliderect(p.rect) for p in self.pelotas)

    # ---- datos ----
    def _feat_pelota(self, p: Pelota) -> Tuple[float, float, float, float]:
        return (
            float(p.rect.centerx - self.jugador.centerx),
            float(p.rect.centery - self.jugador.centery),
            float(p.vx),
            float(p.vy),
        )

    def construir_sample(self, move_dx: int, move_dy: int) -> Sample:
        assert self.perseguidor is not None
        f: List[float] = []
        for i in range(3):
            if i < len(self.pelotas):
                f.extend(self._feat_pelota(self.pelotas[i]))
            else:
                f.extend([0.0, 0.0, 0.0, 0.0])
        return Sample(
            ball1_dx=f[0],
            ball1_dy=f[1],
            ball1_vx=f[2],
            ball1_vy=f[3],
            ball2_dx=f[4],
            ball2_dy=f[5],
            ball2_vx=f[6],
            ball2_vy=f[7],
            ball3_dx=f[8],
            ball3_dy=f[9],
            ball3_vx=f[10],
            ball3_vy=f[11],
            chase_dx=float(self.perseguidor.x - self.jugador.centerx),
            chase_dy=float(self.perseguidor.y - self.jugador.centery),
            player_x=float(self.jugador.centerx),
            player_y=float(self.jugador.centery),
            move_dx=int(move_dx),
            move_dy=int(move_dy),
            accion=dirs_a_accion(move_dx, move_dy),
        )

    def registrar(self, move_dx: int, move_dy: int) -> None:
        self.datos.append(self.construir_sample(move_dx, move_dy))

    def exportar_csv(self) -> str:
        if not self.datos:
            return "No hay datos."
        ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), CSV_NAME)
        with open(ruta, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FEATURE_NAMES)
            w.writeheader()
            for s in self.datos:
                w.writerow(asdict(s))
        return f"Guardado {CSV_NAME} ({len(self.datos)} filas)."

    def cargar_csv(self) -> str:
        """Lee datos_esquivar.csv y lo deja como dataset en memoria (reemplaza el actual)."""
        ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), CSV_NAME)
        if not os.path.exists(ruta):
            return f"No existe {CSV_NAME}. Expórtalo con C o ponlo en la carpeta."
        try:
            datos: List[Sample] = []
            with open(ruta, newline="", encoding="utf-8") as f:
                for fila in csv.DictReader(f):
                    # Si falta alguna columna (p. ej. ball3_* en CSV de 2 pelotas) se rellena con 0
                    d = {k: float(fila.get(k) or 0) for k in FEATURE_NAMES}
                    for k in ("move_dx", "move_dy", "accion"):
                        d[k] = int(d[k])
                    datos.append(Sample(**d))
        except Exception as e:
            return f"Error al leer el CSV: {e}"
        if not datos:
            return "El CSV está vacío."
        self.datos = datos
        self._reset_modelos()  # los modelos viejos ya no corresponden a estos datos
        return f"Cargado {CSV_NAME} ({len(datos)} filas). Presiona T para entrenar."

    # ---- modelos ----
    def _reset_modelos(self) -> None:
        self.modelos = {}
        self.scaler = None
        self.clase_unica = None
        self.modelo_entrenado = False
        self.ultima_accion = None

    def _entradas(self, s: Sample) -> List[float]:
        return [float(getattr(s, c)) for c in COLUMNAS_ENTRADA]

    def entrenar_modelo(self) -> str:
        """Entrena la red neuronal multicapa y el árbol con el mismo dataset (80/20)."""
        if len(self.datos) < 80:
            return "Necesitas más datos (>= 80). Juega en MANUAL."
        X = [self._entradas(s) for s in self.datos]
        y = [s.accion for s in self.datos]
        clases = sorted(set(y))

        self._reset_modelos()
        if len(clases) < 2:
            # Una sola acción en los datos: modelo trivial que siempre la devuelve
            self.clase_unica = int(clases[0])
            self.modelo_entrenado = True
            return (f"Modelo trivial: siempre '{ACCION_NOMBRES[self.clase_unica]}'. "
                    "Juega moviéndote más para tener varias acciones.")

        conteo = {c: y.count(c) for c in clases}
        estratificar = y if min(conteo.values()) >= 2 else None
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=estratificar
        )

        # Red neuronal multicapa: necesita datos escalados
        scaler = StandardScaler()
        X_train_s = scaler.fit_transform(X_train)
        X_test_s = scaler.transform(X_test)
        red = MLPClassifier(
            hidden_layer_sizes=(16, 16),
            activation="relu",
            solver="adam",
            max_iter=500,
            # alpha=5: penaliza los pesos grandes (regularización L2). Con pocos datos y casi
            # todo "quieto", la red no memoriza los pocos movimientos y se queda quieta.
            alpha=5,
            random_state=42,
        )
        red.fit(X_train_s, y_train)
        acc_red = red.score(X_test_s, y_test)

        # Árbol de decisión: no necesita escalar.
        # max_depth=15: sin límite memoriza (100% en entrenamiento); con 15 casi no.
        # min_samples_leaf=30: cada hoja debe tener al menos 30 filas (evita hojas de un solo caso).
        arbol = DecisionTreeClassifier(max_depth=15, min_samples_leaf=30, random_state=42)
        arbol.fit(X_train, y_train)
        acc_arbol = arbol.score(X_test, y_test)

        self.scaler = scaler
        self.modelos = {"red": red, "arbol": arbol}
        self.modelo_entrenado = True
        self.stats_auto = {k: {"golpes": 0, "frames": 0} for k in self.stats_auto}
        return (f"Entrenado con {len(X)} filas. Accuracy test: "
                f"red={acc_red:.3f} | árbol={acc_arbol:.3f}")

    def decision_auto(self) -> Tuple[int, int]:
        """Arma las variables del frame actual, pide la acción al modelo elegido y la convierte a (dx, dy)."""
        if not self.modelo_entrenado:
            return 0, 0
        if self.clase_unica is not None and not self.modelos:
            self.ultima_accion = self.clase_unica
            return accion_a_dirs(self.clase_unica)

        s = self.construir_sample(0, 0)
        X = [self._entradas(s)]
        if self.modelo_elegido == "red":
            X = self.scaler.transform(X)
        accion = int(self.modelos[self.modelo_elegido].predict(X)[0])
        self.ultima_accion = accion
        return accion_a_dirs(accion)

    # ---- gráficas ----
    def graficar_2d(self) -> str:
        """Posición relativa de la pelota 1 (dx vs dy) coloreada por acción."""
        if not self.datos:
            return "No hay datos para graficar."
        fig = plt.figure("Datos - 2D", figsize=(8, 6))
        plt.clf()
        ax = fig.gca()
        sc = ax.scatter(
            [s.ball1_dx for s in self.datos],
            [s.ball1_dy for s in self.datos],
            c=[s.accion for s in self.datos],
            cmap="tab10", vmin=0, vmax=9, alpha=0.6, edgecolors="k", s=25,
        )
        ax.set_xlabel("ball1_dx (distancia en x al muñeco)")
        ax.set_ylabel("ball1_dy (distancia en y al muñeco)")
        ax.set_title("Datos: pelota 1 vs acción tomada")
        ax.grid(True, alpha=0.3)
        fig.colorbar(sc, ax=ax, label="accion (0-8)")
        plt.tight_layout()
        plt.show(block=False)
        plt.draw()
        return "Mostrando gráfica 2D."

    def graficar_3d(self) -> str:
        """ball1_dx, ball1_dy y el tiempo (índice de la fila), coloreado por acción."""
        if not self.datos:
            return "No hay datos para graficar."
        fig = plt.figure("Datos - 3D", figsize=(8, 6))
        plt.clf()
        ax = fig.add_subplot(111, projection="3d")
        ax.scatter(
            [s.ball1_dx for s in self.datos],
            [s.ball1_dy for s in self.datos],
            list(range(len(self.datos))),
            c=[s.accion for s in self.datos],
            cmap="tab10", vmin=0, vmax=9, alpha=0.6, s=20,
        )
        ax.set_xlabel("ball1_dx")
        ax.set_ylabel("ball1_dy")
        ax.set_zlabel("Índice (tiempo)")
        ax.set_title("Datos 3D (color = acción)")
        plt.tight_layout()
        plt.show(block=False)
        plt.draw()
        return "Mostrando gráfica 3D."

    # ---- menú ----
    def _dibujar_menu(self, msg: str = "") -> None:
        self.pantalla.fill(self.NEGRO)
        titulo = self.fuente.render("MENÚ — Esquivar", True, self.BLANCO)
        self.pantalla.blit(titulo, (self.w // 2 - titulo.get_width() // 2, int(50 * self.scale)))

        lineas = [
            "M — Manual (reinicia dataset)",
            "A — Auto (usa el modelo elegido; hay que entrenar antes)",
            "T — Entrenar red neuronal y árbol",
            "R — Auto con red neuronal  |  D — Auto con árbol de decisión",
            "G — Gráfica 2D  |  H — Gráfica 3D",
            "C — Exportar CSV  |  L — Cargar CSV",
            "F — Fullscreen",
            "Q — Salir",
            "",
        ]
        x0 = int(60 * self.scale)
        y = int(120 * self.scale)
        for op in lineas:
            self.pantalla.blit(self.fuente_chica.render(op, True, self.BLANCO), (x0, y))
            y += self.fuente_chica.get_linesize() + 4

        y += 10
        self.pantalla.blit(
            self.fuente_chica.render(
                f"Memoria: {len(self.datos)} | Pelotas: {N_PELOTAS} | "
                f"Modelo entrenado: {'sí' if self.modelo_entrenado else 'no'} | "
                f"Auto usa: {'red neuronal' if self.modelo_elegido == 'red' else 'árbol'}",
                True, self.GRIS),
            (x0, y),
        )
        for nombre, clave in (("Red neuronal", "red"), ("Árbol", "arbol")):
            y += self.fuente_chica.get_linesize() + 2
            st = self.stats_auto[clave]
            seg = st["frames"] / 45
            self.pantalla.blit(
                self.fuente_chica.render(
                    f"{nombre} en auto: {st['golpes']} golpes en {seg:.0f} s", True, self.GRIS),
                (x0, y),
            )
        if msg:
            self.pantalla.blit(
                self.fuente_chica.render(msg, True, self.AMARILLO),
                (x0, y + self.fuente_chica.get_linesize() + 8),
            )
        pygame.display.flip()

    def mostrar_menu(self) -> None:
        msg = ""
        esperando = True
        while esperando and self.corriendo:
            self._dibujar_menu(msg)
            if plt.get_fignums():
                plt.pause(0.001)  # mantiene vivas las ventanas de gráficas
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self.corriendo = False
                    esperando = False
                elif e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_m:
                        self.modo_auto = False
                        self.datos.clear()
                        self._reset_modelos()
                        self.stats_auto = {k: {"golpes": 0, "frames": 0} for k in self.stats_auto}
                        self.colisiones = 0
                        self._reset()
                        esperando = False
                    elif e.key == pygame.K_a:
                        if not self.modelo_entrenado:
                            msg = "Primero entrena (T) en esta sesión."
                        else:
                            self.modo_auto = True
                            self.colisiones = 0
                            self._reset()
                            esperando = False
                    elif e.key == pygame.K_t:
                        msg = self.entrenar_modelo()
                    elif e.key == pygame.K_r:
                        self.modelo_elegido = "red"
                        msg = "El modo auto usará la red neuronal."
                    elif e.key == pygame.K_d:
                        self.modelo_elegido = "arbol"
                        msg = "El modo auto usará el árbol de decisión."
                    elif e.key == pygame.K_g:
                        msg = self.graficar_2d()
                    elif e.key == pygame.K_h:
                        msg = self.graficar_3d()
                    elif e.key == pygame.K_c:
                        msg = self.exportar_csv()
                    elif e.key == pygame.K_l:
                        msg = self.cargar_csv()
                    elif e.key == pygame.K_f:
                        self._toggle_fs()
                    elif e.key == pygame.K_q:
                        self.corriendo = False
                        esperando = False

    def _toggle_fs(self) -> None:
        self._fullscreen = not self._fullscreen
        if self._fullscreen:
            info = pygame.display.Info()
            self.pantalla = pygame.display.set_mode(
                (info.current_w, info.current_h), pygame.FULLSCREEN
            )
        else:
            self.pantalla = pygame.display.set_mode(self._ventana)
        self.w, self.h = self.pantalla.get_size()
        self.fondo = pygame.transform.smoothscale(self.fondo, (self.w, self.h))
        self._reset()

    def _dibujar(self) -> None:
        self.pantalla.blit(self.fondo, (0, 0))
        pygame.draw.line(
            self.pantalla, (255, 255, 255), (self.w // 2, self.h // 2 - 10), (self.w // 2, self.h // 2 + 10), 1
        )
        pygame.draw.line(
            self.pantalla, (255, 255, 255), (self.w // 2 - 10, self.h // 2), (self.w // 2 + 10, self.h // 2), 1
        )

        self.frame_tick += 1
        if self.frame_tick >= 8:
            self.frame_i = (self.frame_i + 1) % len(self.frames)
            self.frame_tick = 0
        self.pantalla.blit(self.frames[self.frame_i], self.jugador.topleft)

        for i, p in enumerate(self.pelotas):
            self.pantalla.blit(self.ball_img if i % 2 == 0 else self.ball_img2, p.rect.topleft)

        assert self.perseguidor is not None
        pygame.draw.circle(
            self.pantalla,
            (220, 60, 60),
            (int(self.perseguidor.x), int(self.perseguidor.y)),
            int(self.perseguidor.radio),
        )
        pygame.draw.circle(
            self.pantalla,
            (255, 200, 200),
            (int(self.perseguidor.x), int(self.perseguidor.y)),
            int(self.perseguidor.radio),
            3,
        )

        modo = "AUTO-" + ("RED" if self.modelo_elegido == "red" else "ARBOL") if self.modo_auto else "MANUAL"
        hud = f"[{modo}] {len(self.datos)}  golpes={self.colisiones}"
        self.pantalla.blit(self.fuente_chica.render(hud, True, self.AMARILLO), (10, 8))

    def jugar(self) -> None:
        reloj = pygame.time.Clock()
        while self.corriendo:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self.corriendo = False
                    return
                if e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_ESCAPE, pygame.K_p):
                        return
                    if e.key == pygame.K_q:
                        self.corriendo = False
                        return
                    if e.key == pygame.K_f:
                        self._toggle_fs()

            keys = pygame.key.get_pressed()
            if self.modo_auto:
                dx, dy = self.decision_auto()
            else:
                dx, dy = self._dir_teclado(keys)
                self.registrar(dx, dy)

            self._mover_jugador(dx, dy)
            self._mover_pelotas()
            self._mover_perseguidor()
            self.frames_vivos += 1
            if self.modo_auto:
                self.stats_auto[self.modelo_elegido]["frames"] += 1

            if self._colision():
                self.colisiones += 1
                if self.modo_auto:
                    self.stats_auto[self.modelo_elegido]["golpes"] += 1
                self._reset()

            self._dibujar()
            pygame.display.flip()
            reloj.tick(45)

    def loop(self) -> None:
        while self.corriendo:
            self.mostrar_menu()
            if self.corriendo:
                self.jugar()
        pygame.quit()


if __name__ == "__main__":
    Juego().loop()
