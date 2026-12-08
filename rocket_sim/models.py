from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Rocket:
    dry_mass: float
    fuel_mass: float
    diameter: float
    drag_coefficient: float = 0.4

    def __post_init__(self):
        values = (self.dry_mass, self.fuel_mass, self.diameter, self.drag_coefficient)
        if not all(math.isfinite(v) for v in values):
            raise ValueError("Все параметры ракеты должны быть конечными числами")
        if self.dry_mass <= 0:
            raise ValueError("Сухая масса должна быть положительной")
        if self.fuel_mass <= 0:
            raise ValueError("Масса топлива должна быть положительной")
        if self.diameter <= 0:
            raise ValueError("Диаметр должен быть положительным")
        if self.drag_coefficient < 0:
            raise ValueError("Коэффициент сопротивления не может быть отрицательным")

    @property
    def initial_mass(self) -> float:
        return self.dry_mass + self.fuel_mass

    @property
    def cross_section_area(self) -> float:
        return math.pi * self.diameter**2 / 4


@dataclass(frozen=True)
class Engine:
    thrust: float
    specific_impulse: float

    def __post_init__(self):
        if not math.isfinite(self.thrust) or not math.isfinite(self.specific_impulse):
            raise ValueError("Параметры двигателя должны быть конечными")
        if self.thrust <= 0 or self.specific_impulse <= 0:
            raise ValueError("Тяга и удельный импульс должны быть положительными")
