import numpy as np
import pytest

from doa import FS, estimate_direction, gcc_phat
from evaluate import angle_error
from simulate import record


def test_gcc_phat_finds_known_delay():
    rng = np.random.default_rng(1)
    b = rng.standard_normal(4800)
    a = np.roll(b, 7)  # a is 7 samples late
    assert gcc_phat(a, b, 20 / FS) == pytest.approx(7 / FS, abs=0.2 / FS)


@pytest.mark.parametrize("az", [0, 45, 133, 270, 359])
def test_direction_with_low_noise(az):
    rng = np.random.default_rng(2)
    az_hat, el_hat = estimate_direction(record(az, 40, 20, rng))
    assert angle_error(az_hat, az) < 3
    assert abs(el_hat - 40) < 5
