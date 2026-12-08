import math

G0 = 9.80665
SEA_LEVEL_DENSITY = 1.225
SCALE_HEIGHT = 8500.0


def air_density(height: float) -> float:
    """Экспоненциальная модель плотности атмосферы, кг/м³."""
    return SEA_LEVEL_DENSITY * math.exp(-max(0.0, height) / SCALE_HEIGHT)


def drag_force(velocity: float, height: float, cd: float, area: float) -> float:
    """Сила сопротивления; знак всегда противоположен скорости."""
    rho = air_density(height)
    return -0.5 * rho * cd * area * velocity * abs(velocity)
