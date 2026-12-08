from dataclasses import dataclass
import math
from .models import Rocket, Engine
from .physics import G0, drag_force


@dataclass
class FlightResult:
    time: list[float]
    height: list[float]
    velocity: list[float]
    acceleration: list[float]
    mass: list[float]
    thrust: list[float]
    drag: list[float]
    burnout_time: float
    burnout_height: float
    burnout_velocity: float
    apogee: float
    time_to_apogee: float
    fuel_used: float

    @property
    def max_speed(self) -> float:
        return max(abs(v) for v in self.velocity)

    @property
    def max_acceleration_g(self) -> float:
        return max(abs(a) for a in self.acceleration) / G0


def simulate_flight(
    rocket: Rocket,
    engine: Engine,
    dt: float = 0.02,
    max_time: float = 1200.0,
) -> FlightResult:
    """Моделирует вертикальный полёт: активный участок и свободный подъём.

    Используется пошаговая схема Эйлера с кинематическим обновлением высоты.
    Плотность воздуха зависит от высоты. Посадка и вращение ракеты не моделируются.
    """
    if not math.isfinite(dt) or dt <= 0:
        raise ValueError("Шаг интегрирования должен быть положительным")
    if not math.isfinite(max_time) or max_time <= 0:
        raise ValueError("max_time должен быть положительным")

    t, h, v = 0.0, 0.0, 0.0
    mass = rocket.initial_mass
    mdot = engine.thrust / (engine.specific_impulse * G0)
    burn_duration = rocket.fuel_mass / mdot

    times, heights, velocities = [t], [h], [v]
    accelerations, masses, thrusts, drags = [], [mass], [], []
    burnout_time = burnout_height = burnout_velocity = None
    apogee_time = None

    while t < max_time:
        powered = t < burn_duration and mass > rocket.dry_mass
        thrust = engine.thrust if powered else 0.0
        drag = drag_force(v, h, rocket.drag_coefficient, rocket.cross_section_area)
        acceleration = (thrust + drag) / mass - G0

        step = min(dt, burn_duration - t) if powered else dt
        if step <= 1e-12:
            powered = False
            thrust = 0.0
            step = dt
            acceleration = (drag_force(v, h, rocket.drag_coefficient,
                                       rocket.cross_section_area)) / mass - G0

        # Сначала обновляем координату по текущей скорости и ускорению.
        new_h = h + v * step + 0.5 * acceleration * step * step
        new_v = v + acceleration * step
        new_mass = max(rocket.dry_mass, mass - mdot * step) if powered else mass
        new_t = t + step

        # Фиксируем точный момент выработки топлива.
        if burnout_time is None and (not powered or new_mass <= rocket.dry_mass + 1e-9):
            burnout_time = new_t
            burnout_height = new_h
            burnout_velocity = new_v

        times.append(new_t)
        heights.append(max(0.0, new_h))
        velocities.append(new_v)
        accelerations.append(acceleration)
        masses.append(new_mass)
        thrusts.append(thrust)
        drags.append(drag)

        t, h, v, mass = new_t, new_h, new_v, new_mass

        if burnout_time is not None and v <= 0:
            # Интерполяция последнего шага до вершины траектории.
            if accelerations[-1] < 0:
                fraction = max(0.0, min(1.0, (v - acceleration * step) / (-acceleration * step)))
                apogee_time = t - step + fraction * step
                apogee = h - (v * v) / (2.0 * accelerations[-1])
            else:
                apogee_time, apogee = t, h
            heights[-1] = max(heights[-1], apogee)
            break

    if burnout_time is None:
        raise RuntimeError("За заданное время топливо не закончилось")
    if apogee_time is None:
        raise RuntimeError("Вершина траектории не достигнута до max_time")

    return FlightResult(
        time=times, height=heights, velocity=velocities,
        acceleration=accelerations, mass=masses, thrust=thrusts,
        drag=drags, burnout_time=burnout_time,
        burnout_height=burnout_height, burnout_velocity=burnout_velocity,
        apogee=apogee, time_to_apogee=apogee_time,
        fuel_used=rocket.fuel_mass,
    )
