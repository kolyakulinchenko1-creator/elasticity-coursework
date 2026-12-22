from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass(frozen=True)
class Point:
    x: float
    y: float

    def shift(self, velocity, dt):
        return Point(self.x + dt * velocity.x, self.y + dt * velocity.y)


@dataclass
class Trajectory:
    times: list[float]
    points: list[Point]


class Body(ABC):
    @abstractmethod
    def grid(self) -> list[Point]:
        """Материальные точки в начальный момент."""


@dataclass
class Rectangle(Body):
    center: Point
    width: float
    height: float

    def __post_init__(self):
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Размеры должны быть положительными")
        if abs(self.center.x) <= self.width/2 or abs(self.center.y) <= self.height/2:
            raise ValueError("Прямоугольник касается или пересекает ось")

    def grid(self):
        # 7 столбцов, 5 строк. Сетка включает углы и центр.
        return [Point(self.center.x + i*self.width/6, self.center.y + j*self.height/4)
                for j in range(-2, 3) for i in range(-3, 4)]
