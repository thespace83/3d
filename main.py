from enum import Enum

import numpy as np
from math import cos, sin, pi

import pygame as pg

SCREEN_WIDTH = 2000
SCREEN_HEIGHT = 2000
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
    MOVE_ON_X = 'move-x'
    MOVE_ANTI_X = 'move-anit-x'
    MOVE_ON_Y = 'move-y'
    MOVE_ANTI_Y = 'move-anit-y'
    MOVE_ON_Z = 'move-z'
    MOVE_ANTI_Z = 'move-anit-z'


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


class PinholeCamera:
    def __init__(self, position: Vector3, d: float | int):
        self.position: Vector3 = position
        self.d: float | int = d

    def draw_projection(self, surface: pg.Surface, obj: list[tuple[Vector3, Vector3]], orientation: 'Orientation',
                        color: tuple[int, int, int] = (255, 255, 0), width: int = 3):
        obj = copy_obj(obj)
        for face in obj:
            for point in face:
                position: 'np.matrix' = np.matmul([point.x, point.y, point.z, 1],
                                                  np.matrix([[-(abs(self.position.z) + abs(self.d)) / (
                                                          point.z + abs(self.position.z)), 0, 0, 0],
                                                             [0, -(abs(self.position.z) + abs(self.d)) / (
                                                                     point.z + abs(self.position.z)), 0, 0],
                                                             [0, 0, 0, 0],
                                                             [0, 0, 0, 1]]))
                point.x = position.item(0)
                point.y = position.item(1)
                point.z = position.item(2)
        draw_obj(surface, orientation, obj, color, width)
        pg.draw.circle(surface, (255, 255, 0), (
                Vector2(CENTER[0], CENTER[1]) +
                self.position.x * orientation.vx * UNIT +
                self.position.y * orientation.vy * UNIT +
                self.position.z * orientation.vz * UNIT), 5)

    def show_projection(self, surface: pg.Surface, orientation: 'Orientation', obj: list[tuple[Vector3, Vector3]]):
        pg.draw.rect(surface, (32, 32, 32), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        obj = copy_obj(obj)
        for face in obj:
            for point in face:
                position: 'np.matrix' = np.matmul([point.x, point.y, point.z, 1],
                                                  np.matrix([[-(abs(self.position.z) + abs(self.d)) / (
                                                          point.z + abs(self.position.z)), 0, 0, 0],
                                                             [0, -(abs(self.position.z) + abs(self.d)) / (
                                                                     point.z + abs(self.position.z)), 0, 0],
                                                             [0, 0, 0, 0],
                                                             [0, 0, 0, 1]]))
                point.x = position.item(0)
                point.y = position.item(1)
                point.z = position.item(2)

        for face in obj:
            start: 'Vector2' = Vector2() + face[0].x * Vector2(-1, 0) + face[0].y * Vector2(0, -1)
            end: 'Vector2' = Vector2() + face[1].x * Vector2(-1, 0) + face[1].y * Vector2(0, -1)
            pg.draw.line(surface, (255, 255, 255),
                         (CENTER[0] + start.x * UNIT, CENTER[1] + start.y * UNIT),
                         (CENTER[0] + end.x * UNIT, CENTER[1] + end.y * UNIT), 3)


def get_basic_transform_matrix(dt: float | int, speed: float | int, t: 'TransformType') -> np.matrix:
    m = np.matrix([[1, 0, 0, 0],
                   [0, 1, 0, 0],
                   [0, 0, 1, 0],
                   [0, 0, 0, 1]])
    if t == TransformType.SCALE_INCREASE:
        m = np.matrix([[1 + dt * speed, 0, 0, 0],
                       [0, 1 + dt * speed, 0, 0],
                       [0, 0, 1 + dt * speed, 0],
                       [0, 0, 0, 1]])
    elif t == TransformType.SCALE_DECREASE:
        m = np.matrix([[1 / (1 + dt * speed), 0, 0, 0],
                       [0, 1 / (1 + dt * speed), 0, 0],
                       [0, 0, 1 / (1 + dt * speed), 0],
                       [0, 0, 0, 1]])
    elif t == TransformType.ROTATION_X_CW:
        m = np.matrix([[1, 0, 0, 0],
                       [0, cos(dt * speed), -sin(dt * speed), 0],
                       [0, sin(dt * speed), cos(dt * speed), 0],
                       [0, 0, 0, 1]])
    elif t == TransformType.ROTATION_X_CCW:
        m = np.matrix([[1, 0, 0, 0],
                       [0, cos(dt * speed), sin(dt * speed), 0],
                       [0, -sin(dt * speed), cos(dt * speed), 0],
                       [0, 0, 0, 1]])
    elif t == TransformType.ROTATION_Y_CW:
        m = np.matrix([[cos(dt * speed), 0, sin(dt * speed), 0],
                       [0, 1, 0, 0],
                       [-sin(dt * speed), 0, cos(dt * speed), 0],
                       [0, 0, 0, 1]])
    elif t == TransformType.ROTATION_Y_CCW:
        m = np.matrix([[cos(dt * speed), 0, -sin(dt * speed), 0],
                       [0, 1, 0, 0],
                       [sin(dt * speed), 0, cos(dt * speed), 0],
                       [0, 0, 0, 1]])
    elif t == TransformType.ROTATION_Z_CW:
        m = np.matrix([[cos(dt * speed), sin(dt * speed), 0, 0],
                       [-sin(dt * speed), cos(dt * speed), 0, 0],
                       [0, 0, 1, 0],
                       [0, 0, 0, 1]])
    elif t == TransformType.ROTATION_Z_CCW:
        m = np.matrix([[cos(dt * speed), -sin(dt * speed), 0, 0],
                       [sin(dt * speed), cos(dt * speed), 0, 0],
                       [0, 0, 1, 0],
                       [0, 0, 0, 1]])
    elif t == TransformType.MOVE_ON_X:
        m = np.matrix([[1, 0, 0, 0],
                       [0, 1, 0, 0],
                       [0, 0, 1, 0],
                       [speed * dt, 0, 0, 1]])
    elif t == TransformType.MOVE_ANTI_X:
        m = np.matrix([[1, 0, 0, 0],
                       [0, 1, 0, 0],
                       [0, 0, 1, 0],
                       [-speed * dt, 0, 0, 1]])
    elif t == TransformType.MOVE_ON_Y:
        m = np.matrix([[1, 0, 0, 0],
                       [0, 1, 0, 0],
                       [0, 0, 1, 0],
                       [0, speed * dt, 0, 1]])
    elif t == TransformType.MOVE_ANTI_Y:
        m = np.matrix([[1, 0, 0, 0],
                       [0, 1, 0, 0],
                       [0, 0, 1, 0],
                       [0, -speed * dt, 0, 1]])
    elif t == TransformType.MOVE_ON_Z:
        m = np.matrix([[1, 0, 0, 0],
                       [0, 1, 0, 0],
                       [0, 0, 1, 0],
                       [0, 0, speed * dt, 1]])
    elif t == TransformType.MOVE_ANTI_Z:
        m = np.matrix([[1, 0, 0, 0],
                       [0, 1, 0, 0],
                       [0, 0, 1, 0],
                       [0, 0, -speed * dt, 1]])
    return m


def draw_obj(surface: pg.Surface, orientation: 'Orientation', obj: list[tuple[Vector3, Vector3]],
             color: tuple[int, int, int] = (255, 255, 255), width: int = 3):
    for face in obj:
        start: 'Vector2' = Vector2() + face[0].x * orientation.vx + face[0].y * orientation.vy + face[
            0].z * orientation.vz
        end: 'Vector2' = Vector2() + face[1].x * orientation.vx + face[1].y * orientation.vy + face[
            1].z * orientation.vz
        pg.draw.line(surface, color,
                     (CENTER[0] + start.x * UNIT, CENTER[1] + start.y * UNIT),
                     (CENTER[0] + end.x * UNIT, CENTER[1] + end.y * UNIT), width)


def apply_transform(obj: list[tuple[Vector3, Vector3]], transform: np.matrix):
    for face in obj:
        for point in face:
            position: 'np.matrix' = np.matmul([point.x, point.y, point.z, 1], transform)
            point.x = position.item(0)
            point.y = position.item(1)
            point.z = position.item(2)


def copy_obj(obj: list[tuple[Vector3, Vector3]]):
    new_obj = []
    for face in obj:
        new_obj.append((face[0].copy(), face[1].copy()))
    return new_obj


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

    biplane: list[tuple[Vector3, Vector3]] = [
        # ================= ФЮЗЕЛЯЖ (продольные сечения с кольцами) =================
        # Сечения: z = -3, -2, -1, 0, 1, 2, 2.8 (нос)
        # Радиусы: 0.2, 0.35, 0.45, 0.5, 0.45, 0.3, 0.1

        # Кольцо z=-3 (r=0.2)
        (Vector3(0.20, 0.00, -3.0), Vector3(0.14, 0.14, -3.0)),
        (Vector3(0.14, 0.14, -3.0), Vector3(0.00, 0.20, -3.0)),
        (Vector3(0.00, 0.20, -3.0), Vector3(-0.14, 0.14, -3.0)),
        (Vector3(-0.14, 0.14, -3.0), Vector3(-0.20, 0.00, -3.0)),
        (Vector3(-0.20, 0.00, -3.0), Vector3(-0.14, -0.14, -3.0)),
        (Vector3(-0.14, -0.14, -3.0), Vector3(0.00, -0.20, -3.0)),
        (Vector3(0.00, -0.20, -3.0), Vector3(0.14, -0.14, -3.0)),
        (Vector3(0.14, -0.14, -3.0), Vector3(0.20, 0.00, -3.0)),

        # Кольцо z=-2 (r=0.35)
        (Vector3(0.35, 0.00, -2.0), Vector3(0.25, 0.25, -2.0)),
        (Vector3(0.25, 0.25, -2.0), Vector3(0.00, 0.35, -2.0)),
        (Vector3(0.00, 0.35, -2.0), Vector3(-0.25, 0.25, -2.0)),
        (Vector3(-0.25, 0.25, -2.0), Vector3(-0.35, 0.00, -2.0)),
        (Vector3(-0.35, 0.00, -2.0), Vector3(-0.25, -0.25, -2.0)),
        (Vector3(-0.25, -0.25, -2.0), Vector3(0.00, -0.35, -2.0)),
        (Vector3(0.00, -0.35, -2.0), Vector3(0.25, -0.25, -2.0)),
        (Vector3(0.25, -0.25, -2.0), Vector3(0.35, 0.00, -2.0)),

        # Кольцо z=-1 (r=0.45)
        (Vector3(0.45, 0.00, -1.0), Vector3(0.32, 0.32, -1.0)),
        (Vector3(0.32, 0.32, -1.0), Vector3(0.00, 0.45, -1.0)),
        (Vector3(0.00, 0.45, -1.0), Vector3(-0.32, 0.32, -1.0)),
        (Vector3(-0.32, 0.32, -1.0), Vector3(-0.45, 0.00, -1.0)),
        (Vector3(-0.45, 0.00, -1.0), Vector3(-0.32, -0.32, -1.0)),
        (Vector3(-0.32, -0.32, -1.0), Vector3(0.00, -0.45, -1.0)),
        (Vector3(0.00, -0.45, -1.0), Vector3(0.32, -0.32, -1.0)),
        (Vector3(0.32, -0.32, -1.0), Vector3(0.45, 0.00, -1.0)),

        # Кольцо z=0 (r=0.5) – середина фюзеляжа
        (Vector3(0.50, 0.00, 0.0), Vector3(0.35, 0.35, 0.0)),
        (Vector3(0.35, 0.35, 0.0), Vector3(0.00, 0.50, 0.0)),
        (Vector3(0.00, 0.50, 0.0), Vector3(-0.35, 0.35, 0.0)),
        (Vector3(-0.35, 0.35, 0.0), Vector3(-0.50, 0.00, 0.0)),
        (Vector3(-0.50, 0.00, 0.0), Vector3(-0.35, -0.35, 0.0)),
        (Vector3(-0.35, -0.35, 0.0), Vector3(0.00, -0.50, 0.0)),
        (Vector3(0.00, -0.50, 0.0), Vector3(0.35, -0.35, 0.0)),
        (Vector3(0.35, -0.35, 0.0), Vector3(0.50, 0.00, 0.0)),

        # Кольцо z=1 (r=0.45)
        (Vector3(0.45, 0.00, 1.0), Vector3(0.32, 0.32, 1.0)),
        (Vector3(0.32, 0.32, 1.0), Vector3(0.00, 0.45, 1.0)),
        (Vector3(0.00, 0.45, 1.0), Vector3(-0.32, 0.32, 1.0)),
        (Vector3(-0.32, 0.32, 1.0), Vector3(-0.45, 0.00, 1.0)),
        (Vector3(-0.45, 0.00, 1.0), Vector3(-0.32, -0.32, 1.0)),
        (Vector3(-0.32, -0.32, 1.0), Vector3(0.00, -0.45, 1.0)),
        (Vector3(0.00, -0.45, 1.0), Vector3(0.32, -0.32, 1.0)),
        (Vector3(0.32, -0.32, 1.0), Vector3(0.45, 0.00, 1.0)),

        # Кольцо z=2 (r=0.3)
        (Vector3(0.30, 0.00, 2.0), Vector3(0.21, 0.21, 2.0)),
        (Vector3(0.21, 0.21, 2.0), Vector3(0.00, 0.30, 2.0)),
        (Vector3(0.00, 0.30, 2.0), Vector3(-0.21, 0.21, 2.0)),
        (Vector3(-0.21, 0.21, 2.0), Vector3(-0.30, 0.00, 2.0)),
        (Vector3(-0.30, 0.00, 2.0), Vector3(-0.21, -0.21, 2.0)),
        (Vector3(-0.21, -0.21, 2.0), Vector3(0.00, -0.30, 2.0)),
        (Vector3(0.00, -0.30, 2.0), Vector3(0.21, -0.21, 2.0)),
        (Vector3(0.21, -0.21, 2.0), Vector3(0.30, 0.00, 2.0)),

        # Кольцо z=2.8 (нос, r=0.1)
        (Vector3(0.10, 0.00, 2.8), Vector3(0.07, 0.07, 2.8)),
        (Vector3(0.07, 0.07, 2.8), Vector3(0.00, 0.10, 2.8)),
        (Vector3(0.00, 0.10, 2.8), Vector3(-0.07, 0.07, 2.8)),
        (Vector3(-0.07, 0.07, 2.8), Vector3(-0.10, 0.00, 2.8)),
        (Vector3(-0.10, 0.00, 2.8), Vector3(-0.07, -0.07, 2.8)),
        (Vector3(-0.07, -0.07, 2.8), Vector3(0.00, -0.10, 2.8)),
        (Vector3(0.00, -0.10, 2.8), Vector3(0.07, -0.07, 2.8)),
        (Vector3(0.07, -0.07, 2.8), Vector3(0.10, 0.00, 2.8)),

        # Продольные рёбра между кольцами (соединяем соответствующие точки 0..7)
        # z -3 -> -2
        (Vector3(0.20, 0.00, -3.0), Vector3(0.35, 0.00, -2.0)),
        (Vector3(0.14, 0.14, -3.0), Vector3(0.25, 0.25, -2.0)),
        (Vector3(0.00, 0.20, -3.0), Vector3(0.00, 0.35, -2.0)),
        (Vector3(-0.14, 0.14, -3.0), Vector3(-0.25, 0.25, -2.0)),
        (Vector3(-0.20, 0.00, -3.0), Vector3(-0.35, 0.00, -2.0)),
        (Vector3(-0.14, -0.14, -3.0), Vector3(-0.25, -0.25, -2.0)),
        (Vector3(0.00, -0.20, -3.0), Vector3(0.00, -0.35, -2.0)),
        (Vector3(0.14, -0.14, -3.0), Vector3(0.25, -0.25, -2.0)),

        # z -2 -> -1
        (Vector3(0.35, 0.00, -2.0), Vector3(0.45, 0.00, -1.0)),
        (Vector3(0.25, 0.25, -2.0), Vector3(0.32, 0.32, -1.0)),
        (Vector3(0.00, 0.35, -2.0), Vector3(0.00, 0.45, -1.0)),
        (Vector3(-0.25, 0.25, -2.0), Vector3(-0.32, 0.32, -1.0)),
        (Vector3(-0.35, 0.00, -2.0), Vector3(-0.45, 0.00, -1.0)),
        (Vector3(-0.25, -0.25, -2.0), Vector3(-0.32, -0.32, -1.0)),
        (Vector3(0.00, -0.35, -2.0), Vector3(0.00, -0.45, -1.0)),
        (Vector3(0.25, -0.25, -2.0), Vector3(0.32, -0.32, -1.0)),

        # z -1 -> 0
        (Vector3(0.45, 0.00, -1.0), Vector3(0.50, 0.00, 0.0)),
        (Vector3(0.32, 0.32, -1.0), Vector3(0.35, 0.35, 0.0)),
        (Vector3(0.00, 0.45, -1.0), Vector3(0.00, 0.50, 0.0)),
        (Vector3(-0.32, 0.32, -1.0), Vector3(-0.35, 0.35, 0.0)),
        (Vector3(-0.45, 0.00, -1.0), Vector3(-0.50, 0.00, 0.0)),
        (Vector3(-0.32, -0.32, -1.0), Vector3(-0.35, -0.35, 0.0)),
        (Vector3(0.00, -0.45, -1.0), Vector3(0.00, -0.50, 0.0)),
        (Vector3(0.32, -0.32, -1.0), Vector3(0.35, -0.35, 0.0)),

        # z 0 -> 1
        (Vector3(0.50, 0.00, 0.0), Vector3(0.45, 0.00, 1.0)),
        (Vector3(0.35, 0.35, 0.0), Vector3(0.32, 0.32, 1.0)),
        (Vector3(0.00, 0.50, 0.0), Vector3(0.00, 0.45, 1.0)),
        (Vector3(-0.35, 0.35, 0.0), Vector3(-0.32, 0.32, 1.0)),
        (Vector3(-0.50, 0.00, 0.0), Vector3(-0.45, 0.00, 1.0)),
        (Vector3(-0.35, -0.35, 0.0), Vector3(-0.32, -0.32, 1.0)),
        (Vector3(0.00, -0.50, 0.0), Vector3(0.00, -0.45, 1.0)),
        (Vector3(0.35, -0.35, 0.0), Vector3(0.32, -0.32, 1.0)),

        # z 1 -> 2
        (Vector3(0.45, 0.00, 1.0), Vector3(0.30, 0.00, 2.0)),
        (Vector3(0.32, 0.32, 1.0), Vector3(0.21, 0.21, 2.0)),
        (Vector3(0.00, 0.45, 1.0), Vector3(0.00, 0.30, 2.0)),
        (Vector3(-0.32, 0.32, 1.0), Vector3(-0.21, 0.21, 2.0)),
        (Vector3(-0.45, 0.00, 1.0), Vector3(-0.30, 0.00, 2.0)),
        (Vector3(-0.32, -0.32, 1.0), Vector3(-0.21, -0.21, 2.0)),
        (Vector3(0.00, -0.45, 1.0), Vector3(0.00, -0.30, 2.0)),
        (Vector3(0.32, -0.32, 1.0), Vector3(0.21, -0.21, 2.0)),

        # z 2 -> 2.8
        (Vector3(0.30, 0.00, 2.0), Vector3(0.10, 0.00, 2.8)),
        (Vector3(0.21, 0.21, 2.0), Vector3(0.07, 0.07, 2.8)),
        (Vector3(0.00, 0.30, 2.0), Vector3(0.00, 0.10, 2.8)),
        (Vector3(-0.21, 0.21, 2.0), Vector3(-0.07, 0.07, 2.8)),
        (Vector3(-0.30, 0.00, 2.0), Vector3(-0.10, 0.00, 2.8)),
        (Vector3(-0.21, -0.21, 2.0), Vector3(-0.07, -0.07, 2.8)),
        (Vector3(0.00, -0.30, 2.0), Vector3(0.00, -0.10, 2.8)),
        (Vector3(0.21, -0.21, 2.0), Vector3(0.07, -0.07, 2.8)),

        # ================= ВЕРХНЕЕ КРЫЛО (y = 0.5) =================
        # Контур
        (Vector3(-3.5, 0.5, -0.5), Vector3(-3.5, 0.5, 0.5)),
        (Vector3(-3.5, 0.5, 0.5), Vector3(3.5, 0.5, 0.5)),
        (Vector3(3.5, 0.5, 0.5), Vector3(3.5, 0.5, -0.5)),
        (Vector3(3.5, 0.5, -0.5), Vector3(-3.5, 0.5, -0.5)),

        # Нервюры верхнего крыла (x = -2.5, -1.5, -0.5, 0.5, 1.5, 2.5)
        (Vector3(-2.5, 0.5, -0.5), Vector3(-2.5, 0.5, 0.5)),
        (Vector3(-1.5, 0.5, -0.5), Vector3(-1.5, 0.5, 0.5)),
        (Vector3(-0.5, 0.5, -0.5), Vector3(-0.5, 0.5, 0.5)),
        (Vector3(0.5, 0.5, -0.5), Vector3(0.5, 0.5, 0.5)),
        (Vector3(1.5, 0.5, -0.5), Vector3(1.5, 0.5, 0.5)),
        (Vector3(2.5, 0.5, -0.5), Vector3(2.5, 0.5, 0.5)),

        # ================= НИЖНЕЕ КРЫЛО (y = -0.5) =================
        # Контур
        (Vector3(-3.5, -0.5, -0.5), Vector3(-3.5, -0.5, 0.5)),
        (Vector3(-3.5, -0.5, 0.5), Vector3(3.5, -0.5, 0.5)),
        (Vector3(3.5, -0.5, 0.5), Vector3(3.5, -0.5, -0.5)),
        (Vector3(3.5, -0.5, -0.5), Vector3(-3.5, -0.5, -0.5)),

        # Нервюры нижнего крыла (те же x)
        (Vector3(-2.5, -0.5, -0.5), Vector3(-2.5, -0.5, 0.5)),
        (Vector3(-1.5, -0.5, -0.5), Vector3(-1.5, -0.5, 0.5)),
        (Vector3(-0.5, -0.5, -0.5), Vector3(-0.5, -0.5, 0.5)),
        (Vector3(0.5, -0.5, -0.5), Vector3(0.5, -0.5, 0.5)),
        (Vector3(1.5, -0.5, -0.5), Vector3(1.5, -0.5, 0.5)),
        (Vector3(2.5, -0.5, -0.5), Vector3(2.5, -0.5, 0.5)),

        # ================= СТОЙКИ МЕЖДУ КРЫЛЬЯМИ (z=0) =================
        (Vector3(-3.5, -0.5, 0.0), Vector3(-3.5, 0.5, 0.0)),
        (Vector3(-2.5, -0.5, 0.0), Vector3(-2.5, 0.5, 0.0)),
        (Vector3(-1.5, -0.5, 0.0), Vector3(-1.5, 0.5, 0.0)),
        (Vector3(-0.5, -0.5, 0.0), Vector3(-0.5, 0.5, 0.0)),
        (Vector3(0.5, -0.5, 0.0), Vector3(0.5, 0.5, 0.0)),
        (Vector3(1.5, -0.5, 0.0), Vector3(1.5, 0.5, 0.0)),
        (Vector3(2.5, -0.5, 0.0), Vector3(2.5, 0.5, 0.0)),
        (Vector3(3.5, -0.5, 0.0), Vector3(3.5, 0.5, 0.0)),

        # ================= ХВОСТОВОЕ ОПЕРЕНИЕ =================
        # Горизонтальный стабилизатор (y=0, z от -3.3 до -2.7)
        (Vector3(-1.5, 0.0, -2.7), Vector3(1.5, 0.0, -2.7)),
        (Vector3(1.5, 0.0, -2.7), Vector3(1.5, 0.0, -3.3)),
        (Vector3(1.5, 0.0, -3.3), Vector3(-1.5, 0.0, -3.3)),
        (Vector3(-1.5, 0.0, -3.3), Vector3(-1.5, 0.0, -2.7)),
        # Нервюры стабилизатора
        (Vector3(-0.5, 0.0, -2.7), Vector3(-0.5, 0.0, -3.3)),
        (Vector3(0.5, 0.0, -2.7), Vector3(0.5, 0.0, -3.3)),

        # Вертикальный киль (x=0, y от 0 до 0.7, z от -3.3 до -2.7)
        (Vector3(0.0, 0.0, -2.7), Vector3(0.0, 0.7, -2.8)),
        (Vector3(0.0, 0.7, -2.8), Vector3(0.0, 0.7, -3.1)),
        (Vector3(0.0, 0.7, -3.1), Vector3(0.0, 0.0, -3.3)),
        (Vector3(0.0, 0.0, -3.3), Vector3(0.0, 0.0, -2.7)),

        # ================= ШАССИ =================
        # Основные стойки
        (Vector3(-1.0, -0.5, 0.0), Vector3(-1.0, -1.2, 0.0)),
        (Vector3(1.0, -0.5, 0.0), Vector3(1.0, -1.2, 0.0)),

        # Левое колесо (центр -1.0, -1.2, 0) радиус 0.3
        (Vector3(-0.70, -1.20, 0.0), Vector3(-0.79, -0.99, 0.0)),
        (Vector3(-0.79, -0.99, 0.0), Vector3(-1.00, -0.90, 0.0)),
        (Vector3(-1.00, -0.90, 0.0), Vector3(-1.21, -0.99, 0.0)),
        (Vector3(-1.21, -0.99, 0.0), Vector3(-1.30, -1.20, 0.0)),
        (Vector3(-1.30, -1.20, 0.0), Vector3(-1.21, -1.41, 0.0)),
        (Vector3(-1.21, -1.41, 0.0), Vector3(-1.00, -1.50, 0.0)),
        (Vector3(-1.00, -1.50, 0.0), Vector3(-0.79, -1.41, 0.0)),
        (Vector3(-0.79, -1.41, 0.0), Vector3(-0.70, -1.20, 0.0)),

        # Правое колесо (центр 1.0, -1.2, 0) радиус 0.3
        (Vector3(1.30, -1.20, 0.0), Vector3(1.21, -0.99, 0.0)),
        (Vector3(1.21, -0.99, 0.0), Vector3(1.00, -0.90, 0.0)),
        (Vector3(1.00, -0.90, 0.0), Vector3(0.79, -0.99, 0.0)),
        (Vector3(0.79, -0.99, 0.0), Vector3(0.70, -1.20, 0.0)),
        (Vector3(0.70, -1.20, 0.0), Vector3(0.79, -1.41, 0.0)),
        (Vector3(0.79, -1.41, 0.0), Vector3(1.00, -1.50, 0.0)),
        (Vector3(1.00, -1.50, 0.0), Vector3(1.21, -1.41, 0.0)),
        (Vector3(1.21, -1.41, 0.0), Vector3(1.30, -1.20, 0.0)),

        # Хвостовая стойка и колесо
        (Vector3(0.00, -0.35, -2.0), Vector3(0.00, -0.70, -2.5)),
        # Хвостовое колесо (центр 0, -0.7, -2.5) радиус 0.15
        (Vector3(0.15, -0.70, -2.5), Vector3(0.11, -0.59, -2.5)),
        (Vector3(0.11, -0.59, -2.5), Vector3(0.00, -0.55, -2.5)),
        (Vector3(0.00, -0.55, -2.5), Vector3(-0.11, -0.59, -2.5)),
        (Vector3(-0.11, -0.59, -2.5), Vector3(-0.15, -0.70, -2.5)),
        (Vector3(-0.15, -0.70, -2.5), Vector3(-0.11, -0.81, -2.5)),
        (Vector3(-0.11, -0.81, -2.5), Vector3(0.00, -0.85, -2.5)),
        (Vector3(0.00, -0.85, -2.5), Vector3(0.11, -0.81, -2.5)),
        (Vector3(0.11, -0.81, -2.5), Vector3(0.15, -0.70, -2.5)),

        # ================= ПРОПЕЛЛЕР И НОС =================
        # Лопасти пропеллера
        (Vector3(0.0, -0.5, 2.8), Vector3(0.0, 0.5, 2.8)),
        (Vector3(-0.5, 0.0, 2.8), Vector3(0.5, 0.0, 2.8)),
        # Кок винта
        (Vector3(0.0, 0.0, 2.8), Vector3(0.0, 0.0, 3.1)),

        # ================= КАБИНА (фонарь) =================
        (Vector3(0.0, 0.5, -0.5), Vector3(0.0, 0.7, -0.2)),
        (Vector3(0.0, 0.7, -0.2), Vector3(0.0, 0.75, 0.0)),
        (Vector3(0.0, 0.75, 0.0), Vector3(0.0, 0.7, 0.2)),
        (Vector3(0.0, 0.7, 0.2), Vector3(0.0, 0.5, 0.5)),
    ]

    obj: list[tuple[Vector3, Vector3]] = biplane

    pinhole_camera = PinholeCamera(Vector3(0, 0, -5), 1)

    orientation = Orientation(Vector2(.25, .25), Vector2(0, 1), Vector2(1, 0))

    speed = 1

    clock = pg.time.Clock()
    running = True
    while running:
        dt: float = clock.tick(60) / 1000
        transform = np.matrix([[1, 0, 0, 0],
                               [0, 1, 0, 0],
                               [0, 0, 1, 0],
                               [0, 0, 0, 1]])
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_SPACE:
                    pass

        transforms: dict[int, TransformType] = {
            pg.K_e: TransformType.ROTATION_X_CW,
            pg.K_q: TransformType.ROTATION_X_CCW,
            pg.K_a: TransformType.ROTATION_Y_CW,
            pg.K_d: TransformType.ROTATION_Y_CCW,
            pg.K_z: TransformType.ROTATION_Z_CW,
            pg.K_c: TransformType.ROTATION_Z_CCW,
            pg.K_w: TransformType.SCALE_INCREASE,
            pg.K_s: TransformType.SCALE_DECREASE,
            pg.K_r: TransformType.MOVE_ON_X,
            pg.K_t: TransformType.MOVE_ANTI_X,
            pg.K_f: TransformType.MOVE_ON_Y,
            pg.K_g: TransformType.MOVE_ANTI_Y,
            pg.K_v: TransformType.MOVE_ON_Z,
            pg.K_b: TransformType.MOVE_ANTI_Z,
        }

        for key in transforms.keys():
            if pg.key.get_pressed()[key]:
                transform = get_basic_transform_matrix(dt, speed, transforms[key])

        window.fill((32, 32, 32))
        pg.draw.circle(window, (255, 255, 255), CENTER, 3)

        apply_transform(obj, transform)

        draw_obj(window, orientation, obj)

        Vector3(1, 0, 0).draw(window, orientation, (255, 0, 0))
        Vector3(0, 1, 0).draw(window, orientation, (0, 255, 0))
        Vector3(0, 0, 1).draw(window, orientation, (0, 0, 255))

        if pg.mouse.get_pressed()[0]:
            pinhole_camera.show_projection(window, orientation, obj)
        pg.display.flip()


if __name__ == '__main__':
    main()
