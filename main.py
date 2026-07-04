from enum import Enum

import numpy as np
from math import cos, sin, pi

import pygame as pg

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 1280
CENTER = (SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
UNIT = 200


class TransformType(Enum):
    ROTATION_X_CW = 'rotation-x-cw'
    ROTATION_X_CCW = 'rotation-x-ccw'
    ROTATION_Y_CW = 'rotation-y-cw'
    ROTATION_Y_CCW = 'rotation-y-ccw'
    ROTATION_Z_CW = 'rotation-z-cw'
    ROTATION_Z_CCW = 'rotation-z-ccw'
    SCALE_INCREASE = 'scale-increase'
    SCALE_DECREASE = 'scale-decrease'


class Orientation:
    def __init__(self, vx: 'Vector2', vy: 'Vector2', vz: 'Vector2'):
        self.vx: 'Vector2' = vx
        self.vy: 'Vector2' = vy
        self.vz: 'Vector2' = vz


class Vector2(pg.Vector2):
    def __init__(self, x: float | int = 0, y: float | int = 0):
        super().__init__(x, y)

    def draw(self, surface: pg.Surface, color: tuple[int, int, int] = (255, 255, 255)):
        pg.draw.line(surface, color, CENTER, (CENTER[0] + self.x * UNIT, CENTER[1] + self.y * UNIT), 3)


class Vector3(pg.Vector3):
    def __init__(self, x: float | int = 0, y: float | int = 0, z: float | int = 0):
        super().__init__(x, y, z)

    def draw(self, surface: pg.Surface, orientation: 'Orientation', color: tuple[int, int, int] = (0, 255, 0),
             width: int = 3):
        position = Vector2() + self.x * orientation.vx + self.y * orientation.vy + self.z * orientation.vz
        pg.draw.line(surface, color, CENTER,
                     (CENTER[0] + position.x * UNIT, CENTER[1] + position.y * UNIT), width)


def get_basic_transform_matrix(dt: float | int, speed: float | int, t: 'TransformType') -> np.matrix:
    m = np.matrix([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
    if t == TransformType.SCALE_INCREASE:
        m = np.matrix([[1 + dt * speed, 0, 0],
                       [0, 1 + dt * speed, 0],
                       [0, 0, 1 + dt * speed]])
    elif t == TransformType.SCALE_DECREASE:
        m = np.matrix([[1 / (1 + dt * speed), 0, 0],
                       [0, 1 / (1 + dt * speed), 0],
                       [0, 0, 1 / (1 + dt * speed)]])
    elif t == TransformType.ROTATION_X_CW:
        m = np.matrix([[1, 0, 0],
                       [0, cos(dt * speed), -sin(dt * speed)],
                       [0, sin(dt * speed), cos(dt * speed)]])
    elif t == TransformType.ROTATION_X_CCW:
        m = np.matrix([[1, 0, 0],
                       [0, cos(dt * speed), sin(dt * speed)],
                       [0, -sin(dt * speed), cos(dt * speed)]])
    elif t == TransformType.ROTATION_Y_CW:
        m = np.matrix([[cos(dt * speed), 0, sin(dt * speed)],
                       [0, 1, 0],
                       [-sin(dt * speed), 0, cos(dt * speed)]])
    elif t == TransformType.ROTATION_Y_CCW:
        m = np.matrix([[cos(dt * speed), 0, -sin(dt * speed)],
                       [0, 1, 0],
                       [sin(dt * speed), 0, cos(dt * speed)]])
    elif t == TransformType.ROTATION_Z_CW:
        m = np.matrix([[cos(dt * speed), sin(dt * speed), 0],
                       [-sin(dt * speed), cos(dt * speed), 0],
                       [0, 0, 1]])
    elif t == TransformType.ROTATION_Z_CCW:
        m = np.matrix([[cos(dt * speed), -sin(dt * speed), 0],
                       [sin(dt * speed), cos(dt * speed), 0],
                       [0, 0, 1]])
    return m


def main():
    pg.init()
    window = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pg.NOFRAME)

    cube: list[tuple[Vector3, Vector3]] = [
        (Vector3(-1, -1, -1), Vector3(1, -1, -1)),
        (Vector3(-1, -1, -1), Vector3(-1, -1, 1)),
        (Vector3(1, -1, -1), Vector3(1, -1, 1)),
        (Vector3(-1, -1, 1), Vector3(1, -1, 1)),
        (Vector3(-1, -1, -1), Vector3(-1, 1, -1)),
        (Vector3(-1, -1, 1), Vector3(-1, 1, 1)),
        (Vector3(1, -1, 1), Vector3(1, 1, 1)),
        (Vector3(1, -1, -1), Vector3(1, 1, -1)),
        (Vector3(-1, 1, -1), Vector3(1, 1, -1)),
        (Vector3(-1, 1, -1), Vector3(-1, 1, 1)),
        (Vector3(-1, 1, 1), Vector3(1, 1, 1)),
        (Vector3(1, 1, -1), Vector3(1, 1, 1))
    ]

    teapot: list[tuple[Vector3, Vector3]] = [
        # ================= ТЕЛО (основная сфера) =================
        # Нижнее основание (кольцо)
        (Vector3(0.00, 0.70, 0.60), Vector3(0.42, 0.70, 0.42)),
        (Vector3(0.42, 0.70, 0.42), Vector3(0.60, 0.70, 0.00)),
        (Vector3(0.60, 0.70, 0.00), Vector3(0.42, 0.70, -0.42)),
        (Vector3(0.42, 0.70, -0.42), Vector3(0.00, 0.70, -0.60)),
        (Vector3(0.00, 0.70, -0.60), Vector3(-0.42, 0.70, -0.42)),
        (Vector3(-0.42, 0.70, -0.42), Vector3(-0.60, 0.70, 0.00)),
        (Vector3(-0.60, 0.70, 0.00), Vector3(-0.42, 0.70, 0.42)),
        (Vector3(-0.42, 0.70, 0.42), Vector3(0.00, 0.70, 0.60)),

        # Уровень y = 0.2 (было -0.2)
        (Vector3(0.00, 0.20, 0.80), Vector3(0.57, 0.20, 0.57)),
        (Vector3(0.57, 0.20, 0.57), Vector3(0.80, 0.20, 0.00)),
        (Vector3(0.80, 0.20, 0.00), Vector3(0.57, 0.20, -0.57)),
        (Vector3(0.57, 0.20, -0.57), Vector3(0.00, 0.20, -0.80)),
        (Vector3(0.00, 0.20, -0.80), Vector3(-0.57, 0.20, -0.57)),
        (Vector3(-0.57, 0.20, -0.57), Vector3(-0.80, 0.20, 0.00)),
        (Vector3(-0.80, 0.20, 0.00), Vector3(-0.57, 0.20, 0.57)),
        (Vector3(-0.57, 0.20, 0.57), Vector3(0.00, 0.20, 0.80)),

        # Уровень y = -0.10 (было 0.10)
        (Vector3(0.00, -0.10, 0.65), Vector3(0.46, -0.10, 0.46)),
        (Vector3(0.46, -0.10, 0.46), Vector3(0.65, -0.10, 0.00)),
        (Vector3(0.65, -0.10, 0.00), Vector3(0.46, -0.10, -0.46)),
        (Vector3(0.46, -0.10, -0.46), Vector3(0.00, -0.10, -0.65)),
        (Vector3(0.00, -0.10, -0.65), Vector3(-0.46, -0.10, -0.46)),
        (Vector3(-0.46, -0.10, -0.46), Vector3(-0.65, -0.10, 0.00)),
        (Vector3(-0.65, -0.10, 0.00), Vector3(-0.46, -0.10, 0.46)),
        (Vector3(-0.46, -0.10, 0.46), Vector3(0.00, -0.10, 0.65)),

        # Верхний край тела (переход к крышке) (было y=0.25)
        (Vector3(0.00, -0.25, 0.45), Vector3(0.32, -0.25, 0.32)),
        (Vector3(0.32, -0.25, 0.32), Vector3(0.45, -0.25, 0.00)),
        (Vector3(0.45, -0.25, 0.00), Vector3(0.32, -0.25, -0.32)),
        (Vector3(0.32, -0.25, -0.32), Vector3(0.00, -0.25, -0.45)),
        (Vector3(0.00, -0.25, -0.45), Vector3(-0.32, -0.25, -0.32)),
        (Vector3(-0.32, -0.25, -0.32), Vector3(-0.45, -0.25, 0.00)),
        (Vector3(-0.45, -0.25, 0.00), Vector3(-0.32, -0.25, 0.32)),
        (Vector3(-0.32, -0.25, 0.32), Vector3(0.00, -0.25, 0.45)),

        # Вертикальные рёбра тела (соединяем уровни)
        (Vector3(0.00, 0.70, 0.60), Vector3(0.00, 0.20, 0.80)),
        (Vector3(0.42, 0.70, 0.42), Vector3(0.57, 0.20, 0.57)),
        (Vector3(0.60, 0.70, 0.00), Vector3(0.80, 0.20, 0.00)),
        (Vector3(0.42, 0.70, -0.42), Vector3(0.57, 0.20, -0.57)),
        (Vector3(0.00, 0.70, -0.60), Vector3(0.00, 0.20, -0.80)),
        (Vector3(-0.42, 0.70, -0.42), Vector3(-0.57, 0.20, -0.57)),
        (Vector3(-0.60, 0.70, 0.00), Vector3(-0.80, 0.20, 0.00)),
        (Vector3(-0.42, 0.70, 0.42), Vector3(-0.57, 0.20, 0.57)),

        (Vector3(0.00, 0.20, 0.80), Vector3(0.00, -0.10, 0.65)),
        (Vector3(0.57, 0.20, 0.57), Vector3(0.46, -0.10, 0.46)),
        (Vector3(0.80, 0.20, 0.00), Vector3(0.65, -0.10, 0.00)),
        (Vector3(0.57, 0.20, -0.57), Vector3(0.46, -0.10, -0.46)),
        (Vector3(0.00, 0.20, -0.80), Vector3(0.00, -0.10, -0.65)),
        (Vector3(-0.57, 0.20, -0.57), Vector3(-0.46, -0.10, -0.46)),
        (Vector3(-0.80, 0.20, 0.00), Vector3(-0.65, -0.10, 0.00)),
        (Vector3(-0.57, 0.20, 0.57), Vector3(-0.46, -0.10, 0.46)),

        (Vector3(0.00, -0.10, 0.65), Vector3(0.00, -0.25, 0.45)),
        (Vector3(0.46, -0.10, 0.46), Vector3(0.32, -0.25, 0.32)),
        (Vector3(0.65, -0.10, 0.00), Vector3(0.45, -0.25, 0.00)),
        (Vector3(0.46, -0.10, -0.46), Vector3(0.32, -0.25, -0.32)),
        (Vector3(0.00, -0.10, -0.65), Vector3(0.00, -0.25, -0.45)),
        (Vector3(-0.46, -0.10, -0.46), Vector3(-0.32, -0.25, -0.32)),
        (Vector3(-0.65, -0.10, 0.00), Vector3(-0.45, -0.25, 0.00)),
        (Vector3(-0.46, -0.10, 0.46), Vector3(-0.32, -0.25, 0.32)),

        # ================= КРЫШКА =================
        # Основание крышки (y=-0.25) уже есть в теле
        # Уровень y=-0.45
        (Vector3(0.00, -0.45, 0.30), Vector3(0.21, -0.45, 0.21)),
        (Vector3(0.21, -0.45, 0.21), Vector3(0.30, -0.45, 0.00)),
        (Vector3(0.30, -0.45, 0.00), Vector3(0.21, -0.45, -0.21)),
        (Vector3(0.21, -0.45, -0.21), Vector3(0.00, -0.45, -0.30)),
        (Vector3(0.00, -0.45, -0.30), Vector3(-0.21, -0.45, -0.21)),
        (Vector3(-0.21, -0.45, -0.21), Vector3(-0.30, -0.45, 0.00)),
        (Vector3(-0.30, -0.45, 0.00), Vector3(-0.21, -0.45, 0.21)),
        (Vector3(-0.21, -0.45, 0.21), Vector3(0.00, -0.45, 0.30)),

        # Уровень y=-0.60 (почти вершина)
        (Vector3(0.00, -0.60, 0.15), Vector3(0.11, -0.60, 0.11)),
        (Vector3(0.11, -0.60, 0.11), Vector3(0.15, -0.60, 0.00)),
        (Vector3(0.15, -0.60, 0.00), Vector3(0.11, -0.60, -0.11)),
        (Vector3(0.11, -0.60, -0.11), Vector3(0.00, -0.60, -0.15)),
        (Vector3(0.00, -0.60, -0.15), Vector3(-0.11, -0.60, -0.11)),
        (Vector3(-0.11, -0.60, -0.11), Vector3(-0.15, -0.60, 0.00)),
        (Vector3(-0.15, -0.60, 0.00), Vector3(-0.11, -0.60, 0.11)),
        (Vector3(-0.11, -0.60, 0.11), Vector3(0.00, -0.60, 0.15)),

        # Вертикальные ребра крышки
        (Vector3(0.00, -0.25, 0.45), Vector3(0.00, -0.45, 0.30)),
        (Vector3(0.32, -0.25, 0.32), Vector3(0.21, -0.45, 0.21)),
        (Vector3(0.45, -0.25, 0.00), Vector3(0.30, -0.45, 0.00)),
        (Vector3(0.32, -0.25, -0.32), Vector3(0.21, -0.45, -0.21)),
        (Vector3(0.00, -0.25, -0.45), Vector3(0.00, -0.45, -0.30)),
        (Vector3(-0.32, -0.25, -0.32), Vector3(-0.21, -0.45, -0.21)),
        (Vector3(-0.45, -0.25, 0.00), Vector3(-0.30, -0.45, 0.00)),
        (Vector3(-0.32, -0.25, 0.32), Vector3(-0.21, -0.45, 0.21)),

        (Vector3(0.00, -0.45, 0.30), Vector3(0.00, -0.60, 0.15)),
        (Vector3(0.21, -0.45, 0.21), Vector3(0.11, -0.60, 0.11)),
        (Vector3(0.30, -0.45, 0.00), Vector3(0.15, -0.60, 0.00)),
        (Vector3(0.21, -0.45, -0.21), Vector3(0.11, -0.60, -0.11)),
        (Vector3(0.00, -0.45, -0.30), Vector3(0.00, -0.60, -0.15)),
        (Vector3(-0.21, -0.45, -0.21), Vector3(-0.11, -0.60, -0.11)),
        (Vector3(-0.30, -0.45, 0.00), Vector3(-0.15, -0.60, 0.00)),
        (Vector3(-0.21, -0.45, 0.21), Vector3(-0.11, -0.60, 0.11)),

        # Пимпочка на крышке
        (Vector3(0.00, -0.60, 0.00), Vector3(0.00, -0.70, 0.00)),
        (Vector3(0.00, -0.68, 0.06), Vector3(0.00, -0.68, -0.06)),
        (Vector3(0.06, -0.68, 0.00), Vector3(-0.06, -0.68, 0.00)),
        (Vector3(0.00, -0.70, 0.00), Vector3(0.00, -0.68, 0.06)),
        (Vector3(0.00, -0.70, 0.00), Vector3(0.06, -0.68, 0.00)),
        (Vector3(0.00, -0.70, 0.00), Vector3(0.00, -0.68, -0.06)),
        (Vector3(0.00, -0.70, 0.00), Vector3(-0.06, -0.68, 0.00)),

        # ================= НОСИК =================
        # Сечение 1 (у основания)
        (Vector3(0.65, 0.00, 0.15), Vector3(0.65, -0.11, 0.11)),
        (Vector3(0.65, -0.11, 0.11), Vector3(0.65, -0.15, 0.00)),
        (Vector3(0.65, -0.15, 0.00), Vector3(0.65, -0.11, -0.11)),
        (Vector3(0.65, -0.11, -0.11), Vector3(0.65, 0.00, -0.15)),
        (Vector3(0.65, 0.00, -0.15), Vector3(0.65, 0.11, -0.11)),
        (Vector3(0.65, 0.11, -0.11), Vector3(0.65, 0.15, 0.00)),
        (Vector3(0.65, 0.15, 0.00), Vector3(0.65, 0.11, 0.11)),
        (Vector3(0.65, 0.11, 0.11), Vector3(0.65, 0.00, 0.15)),

        # Сечение 2
        (Vector3(0.85, -0.15, 0.17), Vector3(0.85, -0.23, 0.13)),
        (Vector3(0.85, -0.23, 0.13), Vector3(0.85, -0.27, 0.05)),
        (Vector3(0.85, -0.27, 0.05), Vector3(0.85, -0.23, -0.03)),
        (Vector3(0.85, -0.23, -0.03), Vector3(0.85, -0.15, -0.07)),
        (Vector3(0.85, -0.15, -0.07), Vector3(0.85, -0.07, -0.03)),
        (Vector3(0.85, -0.07, -0.03), Vector3(0.85, -0.03, 0.05)),
        (Vector3(0.85, -0.03, 0.05), Vector3(0.85, -0.07, 0.13)),
        (Vector3(0.85, -0.07, 0.13), Vector3(0.85, -0.15, 0.17)),

        # Сечение 3
        (Vector3(1.10, -0.30, 0.20), Vector3(1.10, -0.37, 0.14)),
        (Vector3(1.10, -0.37, 0.14), Vector3(1.10, -0.40, 0.10)),
        (Vector3(1.10, -0.40, 0.10), Vector3(1.10, -0.37, 0.06)),
        (Vector3(1.10, -0.37, 0.06), Vector3(1.10, -0.30, 0.00)),
        (Vector3(1.10, -0.30, 0.00), Vector3(1.10, -0.23, 0.06)),
        (Vector3(1.10, -0.23, 0.06), Vector3(1.10, -0.20, 0.10)),
        (Vector3(1.10, -0.20, 0.10), Vector3(1.10, -0.23, 0.14)),
        (Vector3(1.10, -0.23, 0.14), Vector3(1.10, -0.30, 0.20)),

        # Сечение 4
        (Vector3(1.30, -0.45, 0.23), Vector3(1.30, -0.51, 0.18)),
        (Vector3(1.30, -0.51, 0.18), Vector3(1.30, -0.53, 0.15)),
        (Vector3(1.30, -0.53, 0.15), Vector3(1.30, -0.51, 0.12)),
        (Vector3(1.30, -0.51, 0.12), Vector3(1.30, -0.45, 0.07)),
        (Vector3(1.30, -0.45, 0.07), Vector3(1.30, -0.39, 0.12)),
        (Vector3(1.30, -0.39, 0.12), Vector3(1.30, -0.37, 0.15)),
        (Vector3(1.30, -0.37, 0.15), Vector3(1.30, -0.39, 0.18)),
        (Vector3(1.30, -0.39, 0.18), Vector3(1.30, -0.45, 0.23)),

        # Кончик носика (отверстие)
        (Vector3(1.45, -0.55, 0.24), Vector3(1.45, -0.58, 0.22)),
        (Vector3(1.45, -0.58, 0.22), Vector3(1.45, -0.60, 0.20)),
        (Vector3(1.45, -0.60, 0.20), Vector3(1.45, -0.58, 0.18)),
        (Vector3(1.45, -0.58, 0.18), Vector3(1.45, -0.55, 0.16)),
        (Vector3(1.45, -0.55, 0.16), Vector3(1.45, -0.52, 0.18)),
        (Vector3(1.45, -0.52, 0.18), Vector3(1.45, -0.50, 0.20)),
        (Vector3(1.45, -0.50, 0.20), Vector3(1.45, -0.52, 0.22)),
        (Vector3(1.45, -0.52, 0.22), Vector3(1.45, -0.55, 0.24)),

        # Продольные линии носика
        (Vector3(0.65, 0.00, 0.15), Vector3(0.85, -0.15, 0.17)),
        (Vector3(0.65, -0.11, 0.11), Vector3(0.85, -0.23, 0.13)),
        (Vector3(0.65, -0.15, 0.00), Vector3(0.85, -0.27, 0.05)),
        (Vector3(0.65, -0.11, -0.11), Vector3(0.85, -0.23, -0.03)),
        (Vector3(0.65, 0.00, -0.15), Vector3(0.85, -0.15, -0.07)),
        (Vector3(0.65, 0.11, -0.11), Vector3(0.85, -0.07, -0.03)),
        (Vector3(0.65, 0.15, 0.00), Vector3(0.85, -0.03, 0.05)),
        (Vector3(0.65, 0.11, 0.11), Vector3(0.85, -0.07, 0.13)),

        (Vector3(0.85, -0.15, 0.17), Vector3(1.10, -0.30, 0.20)),
        (Vector3(0.85, -0.23, 0.13), Vector3(1.10, -0.37, 0.14)),
        (Vector3(0.85, -0.27, 0.05), Vector3(1.10, -0.40, 0.10)),
        (Vector3(0.85, -0.23, -0.03), Vector3(1.10, -0.37, 0.06)),
        (Vector3(0.85, -0.15, -0.07), Vector3(1.10, -0.30, 0.00)),
        (Vector3(0.85, -0.07, -0.03), Vector3(1.10, -0.23, 0.06)),
        (Vector3(0.85, -0.03, 0.05), Vector3(1.10, -0.20, 0.10)),
        (Vector3(0.85, -0.07, 0.13), Vector3(1.10, -0.23, 0.14)),

        (Vector3(1.10, -0.30, 0.20), Vector3(1.30, -0.45, 0.23)),
        (Vector3(1.10, -0.37, 0.14), Vector3(1.30, -0.51, 0.18)),
        (Vector3(1.10, -0.40, 0.10), Vector3(1.30, -0.53, 0.15)),
        (Vector3(1.10, -0.37, 0.06), Vector3(1.30, -0.51, 0.12)),
        (Vector3(1.10, -0.30, 0.00), Vector3(1.30, -0.45, 0.07)),
        (Vector3(1.10, -0.23, 0.06), Vector3(1.30, -0.39, 0.12)),
        (Vector3(1.10, -0.20, 0.10), Vector3(1.30, -0.37, 0.15)),
        (Vector3(1.10, -0.23, 0.14), Vector3(1.30, -0.39, 0.18)),

        (Vector3(1.30, -0.45, 0.23), Vector3(1.45, -0.55, 0.24)),
        (Vector3(1.30, -0.51, 0.18), Vector3(1.45, -0.58, 0.22)),
        (Vector3(1.30, -0.53, 0.15), Vector3(1.45, -0.60, 0.20)),
        (Vector3(1.30, -0.51, 0.12), Vector3(1.45, -0.58, 0.18)),
        (Vector3(1.30, -0.45, 0.07), Vector3(1.45, -0.55, 0.16)),
        (Vector3(1.30, -0.39, 0.12), Vector3(1.45, -0.52, 0.18)),
        (Vector3(1.30, -0.37, 0.15), Vector3(1.45, -0.50, 0.20)),
        (Vector3(1.30, -0.39, 0.18), Vector3(1.45, -0.52, 0.22)),

        # ================= РУЧКА =================
        # Основная дуга (z = -0.06)
        (Vector3(-0.55, 0.30, -0.06), Vector3(-0.75, 0.10, -0.06)),
        (Vector3(-0.75, 0.10, -0.06), Vector3(-0.90, 0.00, -0.06)),
        (Vector3(-0.90, 0.00, -0.06), Vector3(-0.90, -0.15, -0.06)),
        (Vector3(-0.90, -0.15, -0.06), Vector3(-0.75, -0.25, -0.06)),
        (Vector3(-0.75, -0.25, -0.06), Vector3(-0.55, -0.25, -0.06)),

        # Вторая дуга (z = +0.06)
        (Vector3(-0.55, 0.30, 0.06), Vector3(-0.75, 0.10, 0.06)),
        (Vector3(-0.75, 0.10, 0.06), Vector3(-0.90, 0.00, 0.06)),
        (Vector3(-0.90, 0.00, 0.06), Vector3(-0.90, -0.15, 0.06)),
        (Vector3(-0.90, -0.15, 0.06), Vector3(-0.75, -0.25, 0.06)),
        (Vector3(-0.75, -0.25, 0.06), Vector3(-0.55, -0.25, 0.06)),

        # Перемычки между дугами
        (Vector3(-0.55, 0.30, -0.06), Vector3(-0.55, 0.30, 0.06)),
        (Vector3(-0.75, 0.10, -0.06), Vector3(-0.75, 0.10, 0.06)),
        (Vector3(-0.90, 0.00, -0.06), Vector3(-0.90, 0.00, 0.06)),
        (Vector3(-0.90, -0.15, -0.06), Vector3(-0.90, -0.15, 0.06)),
        (Vector3(-0.75, -0.25, -0.06), Vector3(-0.75, -0.25, 0.06)),
        (Vector3(-0.55, -0.25, -0.06), Vector3(-0.55, -0.25, 0.06)),
    ]

    obj = teapot

    orientation = Orientation(Vector2(1, 0), Vector2(0, 1), Vector2(.25, .25))

    speed = 1

    clock = pg.time.Clock()
    running = True
    while running:
        dt: float = clock.tick(60) / 1000
        transform = np.matrix([[1, 0, 0],
                               [0, 1, 0],
                               [0, 0, 1]])
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_SPACE:
                    transform = np.matrix([[0, 0, 0],
                                           [0, 1, 0],
                                           [0, 0, 1]])

        transforms: dict[int, TransformType] = {
            pg.K_e: TransformType.ROTATION_X_CW,
            pg.K_q: TransformType.ROTATION_X_CCW,
            pg.K_a: TransformType.ROTATION_Y_CW,
            pg.K_d: TransformType.ROTATION_Y_CCW,
            pg.K_z: TransformType.ROTATION_Z_CW,
            pg.K_c: TransformType.ROTATION_Z_CCW,
            pg.K_w: TransformType.SCALE_INCREASE,
            pg.K_s: TransformType.SCALE_DECREASE
        }
        for key in transforms.keys():
            if pg.key.get_pressed()[key]:
                transform = get_basic_transform_matrix(dt, speed, transforms[key])

        window.fill((32, 32, 32))
        pg.draw.circle(window, (255, 255, 255), CENTER, 3)

        for face in obj:
            for point in face:
                position: 'np.matrix' = np.matmul([point.x, point.y, point.z], transform)
                point.x = position.item(0)
                point.y = position.item(1)
                point.z = position.item(2)

        for face in obj:
            start: 'Vector2' = Vector2() + face[0].x * orientation.vx + face[0].y * orientation.vy + face[
                0].z * orientation.vz
            end: 'Vector2' = Vector2() + face[1].x * orientation.vx + face[1].y * orientation.vy + face[
                1].z * orientation.vz
            pg.draw.line(window, (255, 255, 255),
                         (CENTER[0] + start.x * UNIT, CENTER[1] + start.y * UNIT),
                         (CENTER[0] + end.x * UNIT, CENTER[1] + end.y * UNIT), 3)

        Vector3(1, 0, 0).draw(window, orientation, (255, 0, 0))
        Vector3(0, 1, 0).draw(window, orientation, (0, 255, 0))
        Vector3(0, 0, 1).draw(window, orientation, (0, 0, 255))

        pg.display.flip()


if __name__ == '__main__':
    main()
