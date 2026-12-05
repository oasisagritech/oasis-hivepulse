"""Hive summaries. The alert level is an owner design value, not a validated threshold.

Nothing here predicts swarming or queenlessness. It reports numbers only.
"""
import math

BROOD_LOW_C = 34.5   # owner design value
BROOD_HIGH_C = 35.5  # owner design value
MITE_ALERT_PER_DAY = 3.0  # owner design value (spec says 3-5 per day)


def share_in_brood_band(temps_c, low=BROOD_LOW_C, high=BROOD_HIGH_C):
    if not temps_c:
        raise ValueError("no temperatures")
    return sum(low <= t <= high for t in temps_c) / len(temps_c)


def mite_drop_alert(daily_counts, threshold=MITE_ALERT_PER_DAY, days=3):
    """True if the mean of the last `days` daily counts reaches the threshold."""
    if len(daily_counts) < days:
        raise ValueError("not enough days")
    recent = daily_counts[-days:]
    return sum(recent) / days >= threshold


def dominant_frequency(samples, rate_hz, fmin=50.0, fmax=600.0, step=5.0):
    """Frequency (Hz) with the most energy between fmin and fmax, by a simple DFT scan."""
    n = len(samples)
    if n < 16 or rate_hz <= 0:
        raise ValueError("need at least 16 samples and a positive rate")
    mean = sum(samples) / n
    x = [s - mean for s in samples]
    best_f, best_p = fmin, -1.0
    f = fmin
    while f <= fmax:
        w = 2 * math.pi * f / rate_hz
        re = sum(v * math.cos(w * i) for i, v in enumerate(x))
        im = sum(v * math.sin(w * i) for i, v in enumerate(x))
        p = re * re + im * im
        if p > best_p:
            best_f, best_p = f, p
        f += step
    return best_f
