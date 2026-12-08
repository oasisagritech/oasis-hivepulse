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
    """Frequency (Hz) with the most energy between fmin and fmax, by a simple DFT scan.

    The recording is cut into blocks of rate_hz / step samples, so each DFT bin is `step` Hz wide
    and a tone between two scanned frequencies is not lost. Each block has its mean removed and a
    Hann window applied, and the energy is summed over blocks. Scanning a long recording in one
    piece would give bins far narrower than `step`, and a hum that falls between scanned
    frequencies would lose to a weaker harmonic that happens to fall on one.
    """
    n = len(samples)
    if n < 16 or rate_hz <= 0:
        raise ValueError("need at least 16 samples and a positive rate")
    size = max(16, min(n, int(round(rate_hz / step))))
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / size) for i in range(size)]
    blocks = []
    for start in range(0, n - size + 1, size):
        b = samples[start:start + size]
        mean = sum(b) / size
        blocks.append([(v - mean) * w for v, w in zip(b, window)])
    best_f, best_p = fmin, -1.0
    f = fmin
    while f <= fmax:
        w = 2 * math.pi * f / rate_hz
        cos_t = [math.cos(w * i) for i in range(size)]
        sin_t = [math.sin(w * i) for i in range(size)]
        p = 0.0
        for x in blocks:
            re = sum(v * c for v, c in zip(x, cos_t))
            im = sum(v * s for v, s in zip(x, sin_t))
            p += re * re + im * im
        if p > best_p:
            best_f, best_p = f, p
        f += step
    return best_f
