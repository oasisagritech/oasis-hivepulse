"""Virtual build of HivePulse: simulated brood temperature, mite drop and colony hum, run through the
kit's own calculations (src/hivepulse/core.py).

    python sim/hive_mc.py               # default run, under a minute
    python sim/hive_mc.py --runs 500

Each part compares what the kit reports from modelled sensor readings with what the true values
would give. Colony behaviour and sensor errors are assumptions (see sim/README.md); nothing here
is measured.
"""
import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from hivepulse import core  # noqa: E402

STEPS_PER_DAY = 24 * 6               # field protocol: every 10 minutes
DAYS = 14


# --- Brood temperature --------------------------------------------------------------------------
@dataclass(frozen=True)
class TempSensor:
    offset_u: float = 0.0            # calibration error, uniform ±, °C
    placement_c: tuple = (0.0, 0.0)  # sensor sits away from the brood: reads this much lower (range)


TEMP_SETTINGS = {
    "perfect sensor in the brood": TempSensor(),
    "SHT31 in the brood (±0.3 °C)": TempSensor(offset_u=0.3),
    "SHT31 one frame away from the brood": TempSensor(offset_u=0.3, placement_c=(0.5, 2.0)),
}


def brood(rng):
    """14 days of true brood-nest temperature at 10-minute steps for one colony."""
    n = DAYS * STEPS_PER_DAY
    hour = (np.arange(n) / 6) % 24
    setpoint = rng.uniform(34.6, 35.4)          # colonies hold slightly different set points
    swing = rng.uniform(0.1, 0.5)               # how well they hold it through the day
    t = setpoint + swing * np.sin((hour - 15) / 24 * 2 * np.pi) + rng.normal(0, 0.15, n)
    for night in rng.choice(DAYS, size=rng.integers(0, 3), replace=False):  # cold nights
        i = night * STEPS_PER_DAY
        t[i:i + 36] -= rng.uniform(0.5, 1.5)
    return t


def evaluate_temperature(s: TempSensor, runs, seed):
    hive_rng, rng = np.random.default_rng(seed), np.random.default_rng(seed + 1)
    err = []
    for _ in range(runs):
        t = brood(hive_rng)
        m = t + rng.uniform(-s.offset_u, s.offset_u) - rng.uniform(*s.placement_c) + rng.normal(0, 0.05, len(t))
        err.append(abs(core.share_in_brood_band(list(m)) - core.share_in_brood_band(list(t))) * 100)
    err = np.array(err)
    return {"mean_abs_error_points": float(err.mean()), "p90_abs_error_points": float(np.quantile(err, 0.9))}


# --- Mite drop ------------------------------------------------------------------------------------
@dataclass(frozen=True)
class MiteCount:
    detect: float = 1.0              # share of fallen mites counted
    debris_per_day: float = 0.0      # specks counted as mites
    days: int = 3                    # core.mite_drop_alert default


MITE_SETTINGS = {
    "hand count on the tray, 3-day mean": MiteCount(),
    "photo count (85% found, 0.3 false/day), 3-day mean": MiteCount(detect=0.85, debris_per_day=0.3),
    "hand count on the tray, 7-day mean": MiteCount(days=7),
    "photo count, 7-day mean": MiteCount(detect=0.85, debris_per_day=0.3, days=7),
}
SEASON_DAYS = 60


def evaluate_mites(s: MiteCount, runs, seed):
    """Per day, compare the kit's alert with whether the colony's true drop rate (the mean of the
    expected daily drop over the same window) has reached the alert level."""
    col_rng, rng = np.random.default_rng(seed), np.random.default_rng(seed + 1)
    shown = true = false_alarm = missed = 0
    for _ in range(runs):
        rate = col_rng.uniform(0.3, 3.0) * np.exp(col_rng.uniform(0, 0.03) * np.arange(SEASON_DAYS))
        fallen = rng.poisson(rate)
        counted = rng.binomial(fallen, s.detect) + rng.poisson(s.debris_per_day, SEASON_DAYS)
        for d in range(s.days, SEASON_DAYS + 1):
            alert = core.mite_drop_alert([int(c) for c in counted[:d]], days=s.days)
            real = rate[d - s.days:d].mean() >= core.MITE_ALERT_PER_DAY
            shown += alert
            true += real
            false_alarm += alert and not real
            missed += real and not alert
    return {"false_share_of_shown": false_alarm / shown if shown else 0.0,
            "missed_share_of_true": missed / true if true else 0.0}


# --- Colony hum -----------------------------------------------------------------------------------
@dataclass(frozen=True)
class Hum:
    harmonic: tuple = (0.3, 0.8)     # second-harmonic amplitude relative to the fundamental
    tone_hz: float = 100.0           # a steady electrical tone picked up by the microphone cable
    tone_amp: float = 0.0            # its amplitude relative to the hum fundamental


HUM_SETTINGS = {
    "clean hum, fundamental strongest": Hum(),
    "small microphone, second harmonic up to 1.5x the fundamental": Hum(harmonic=(0.3, 1.5)),
    "electrical tone at 100 Hz, 0.5x the hum": Hum(tone_amp=0.5),
    "electrical tone at 100 Hz, 1.5x the hum": Hum(tone_amp=1.5),
}
RATE_HZ, SECONDS = 4000, 1.0


def evaluate_hum(s: Hum, runs, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE_HZ * SECONDS)) / RATE_HZ
    outcome = {"fundamental": 0, "second harmonic": 0, "electrical tone": 0, "other": 0}
    for _ in range(runs):
        f0 = rng.uniform(190, 280)
        x = (np.sin(2 * np.pi * f0 * t + rng.uniform(0, 6.3))
             + rng.uniform(*s.harmonic) * np.sin(4 * np.pi * f0 * t + rng.uniform(0, 6.3))
             + 0.3 * np.sin(6 * np.pi * f0 * t + rng.uniform(0, 6.3))
             + s.tone_amp * np.sin(2 * np.pi * s.tone_hz * t)
             + rng.normal(0, 0.5, len(t)))
        f = core.dominant_frequency([float(v) for v in x], RATE_HZ)
        if abs(f - f0) <= 5:
            outcome["fundamental"] += 1
        elif abs(f - 2 * f0) <= 5:
            outcome["second harmonic"] += 1
        elif abs(f - s.tone_hz) <= 5:
            outcome["electrical tone"] += 1
        else:
            outcome["other"] += 1
    return {k: v / runs for k, v in outcome.items()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--runs", type=int, default=200)
    parser.add_argument("--seed", type=int, default=20261208)
    parser.add_argument("--output", type=Path, default=HERE / "results" / "hive_mc.json")
    args = parser.parse_args(argv)
    report = {"note": "Predicted from assumed colony behaviour and sensor errors; not measured.",
              "runs": args.runs, "seed": args.seed, "brood_temperature": {}, "mite_alert": {}, "hum": {}}
    print("Share of time in the 34.5-35.5 °C band, error in percentage points")
    for name, s in TEMP_SETTINGS.items():
        r = evaluate_temperature(s, args.runs, args.seed)
        report["brood_temperature"][name] = {"sensor": asdict(s), **r}
        print(f"  {name:50s} mean {r['mean_abs_error_points']:5.1f}   p90 {r['p90_abs_error_points']:5.1f}")
    print("\nMite alert (mean drop >= 3/day), per day of a 60-day season")
    for name, s in MITE_SETTINGS.items():
        r = evaluate_mites(s, args.runs, args.seed)
        report["mite_alert"][name] = {"count": asdict(s), **r}
        print(f"  {name:55s} false when shown {r['false_share_of_shown']:5.0%}   missed {r['missed_share_of_true']:5.0%}")
    print("\nWhat dominant_frequency returns")
    for name, s in HUM_SETTINGS.items():
        r = evaluate_hum(s, args.runs, args.seed)
        report["hum"][name] = {"hum": asdict(s), **r}
        print(f"  {name:62s} " + "  ".join(f"{k} {v:4.0%}" for k, v in r.items()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nwrote {args.output}")
    return report


if __name__ == "__main__":
    main()
