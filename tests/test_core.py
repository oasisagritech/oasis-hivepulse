import math
import pytest
from hivepulse.core import share_in_brood_band, mite_drop_alert, dominant_frequency


def test_band_share():
    assert share_in_brood_band([34.4, 34.5, 35.0, 35.6]) == 0.5


def test_mite_alert():
    assert mite_drop_alert([1, 2, 3, 4, 5]) is True
    assert mite_drop_alert([0, 1, 1, 1, 1]) is False


def test_dominant_frequency_finds_a_tone():
    rate = 4000
    x = [math.sin(2 * math.pi * 250 * i / rate) for i in range(800)]
    assert dominant_frequency(x, rate) == pytest.approx(250, abs=5)


def test_bad_input():
    with pytest.raises(ValueError):
        share_in_brood_band([])
    with pytest.raises(ValueError):
        mite_drop_alert([1, 2])
