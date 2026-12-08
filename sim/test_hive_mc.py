"""Checks on the HivePulse simulation."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hive_mc  # noqa: E402
from hivepulse import core  # noqa: E402

RUNS = 40


def test_a_0_3_degree_offset_moves_the_band_share_a_lot():
    exact = hive_mc.evaluate_temperature(hive_mc.TEMP_SETTINGS["perfect sensor in the brood"], RUNS, 5)
    sht31 = hive_mc.evaluate_temperature(hive_mc.TEMP_SETTINGS["SHT31 in the brood (±0.3 °C)"], RUNS, 5)
    away = hive_mc.evaluate_temperature(hive_mc.TEMP_SETTINGS["SHT31 one frame away from the brood"], RUNS, 5)
    assert exact["mean_abs_error_points"] < 2
    assert sht31["mean_abs_error_points"] > 5
    assert away["mean_abs_error_points"] > 40


def test_three_day_mite_alert_is_limited_by_counting_noise():
    r = hive_mc.evaluate_mites(hive_mc.MITE_SETTINGS["hand count on the tray, 3-day mean"], RUNS, 5)
    assert r["false_share_of_shown"] > 0.1 and r["missed_share_of_true"] > 0.1


def test_a_seven_day_window_cuts_false_alerts():
    three = hive_mc.evaluate_mites(hive_mc.MITE_SETTINGS["hand count on the tray, 3-day mean"], RUNS, 5)
    seven = hive_mc.evaluate_mites(hive_mc.MITE_SETTINGS["hand count on the tray, 7-day mean"], RUNS, 5)
    assert seven["false_share_of_shown"] < three["false_share_of_shown"]


def test_hum_fundamental_is_found_on_one_second_recordings():
    r = hive_mc.evaluate_hum(hive_mc.HUM_SETTINGS["clean hum, fundamental strongest"], 15, 5)
    assert r["fundamental"] == 1.0


def test_a_strong_electrical_tone_is_reported_as_the_hum():
    r = hive_mc.evaluate_hum(hive_mc.HUM_SETTINGS["electrical tone at 100 Hz, 1.5x the hum"], 10, 5)
    assert r["electrical tone"] == 1.0


def test_uses_the_kits_own_limits():
    assert (core.BROOD_LOW_C, core.BROOD_HIGH_C, core.MITE_ALERT_PER_DAY) == (34.5, 35.5, 3.0)
