import pytest
from rocket_sim import Rocket, Engine, simulate_flight


def sample():
    return Rocket(500, 1500, 1.2, 0.4), Engine(60000, 300)


def test_flight_reaches_apogee():
    rocket, engine = sample()
    result = simulate_flight(rocket, engine, dt=0.02)
    assert result.apogee > result.burnout_height
    assert result.burnout_time > 0
    assert result.time_to_apogee > result.burnout_time


def test_mass_decreases_during_burn_and_then_stays_constant():
    rocket, engine = sample()
    result = simulate_flight(rocket, engine, dt=0.02)
    assert result.mass[0] == pytest.approx(rocket.initial_mass)
    assert min(result.mass) == pytest.approx(rocket.dry_mass)
    assert result.mass[-1] == pytest.approx(rocket.dry_mass)


def test_data_arrays_are_populated():
    rocket, engine = sample()
    result = simulate_flight(rocket, engine)
    assert len(result.time) == len(result.height) == len(result.velocity)
    assert len(result.acceleration) == len(result.time) - 1


def test_invalid_dt():
    rocket, engine = sample()
    with pytest.raises(ValueError):
        simulate_flight(rocket, engine, dt=0)
