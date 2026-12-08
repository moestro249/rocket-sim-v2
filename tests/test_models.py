import math
import pytest
from rocket_sim.models import Rocket, Engine


def test_rocket_mass_and_area():
    rocket = Rocket(500, 1500, 1.2, 0.4)
    assert rocket.initial_mass == 2000
    assert rocket.cross_section_area == pytest.approx(math.pi * 1.2**2 / 4)


@pytest.mark.parametrize("args", [
    (0, 10, 1, 0.4), (-1, 10, 1, 0.4), (10, -1, 1, 0.4),
    (10, 10, 0, 0.4), (10, 10, 1, -0.1),
    (10, 10, float("nan"), 0.4),
])
def test_invalid_rocket(args):
    with pytest.raises(ValueError):
        Rocket(*args)


def test_engine_validation():
    with pytest.raises(ValueError):
        Engine(0, 300)
