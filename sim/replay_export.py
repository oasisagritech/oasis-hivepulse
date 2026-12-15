"""Repeatable synthetic measurements through the existing calculation and CSV writer."""
import csv
from datetime import datetime, timedelta, timezone
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from hivepulse import core, export


def readings():
    counts = [1, 3, 5, 7]
    temps = [34, 35, 35, 36]
    for i, count in enumerate(counts):
        samples = [math.sin(2 * math.pi * 225 * j / 2000) for j in range(800)]
        yield {"brood_temp_c": temps[i], "mite_drop_per_day": count,
               "dominant_freq_hz": core.dominant_frequency(samples, 2000),
               "in_band_share": core.share_in_brood_band(temps[:i+1]),
               "count_flag": core.mite_drop_alert(counts[:i+1]) if i>=2 else None}


def verify(rows):
    assert all(float(row["dominant_freq_hz"]) == 225 for row in rows)
    assert rows[0]["count_flag"] == "" and rows[2]["count_flag"] == "True"
    assert float(rows[-1]["in_band_share"]) == 0.5


def replay(path):
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf8")
    doi = re.search(r"^doi: (10\.5281/zenodo\.\d+)", citation, re.M)[1]
    version = re.search(r"^version: ([\d.]+)", citation, re.M)[1]
    rows = []
    for i, metrics in enumerate(readings()):
        stamp = start + timedelta(days=i)
        rows.append({"site_id":"SIM", "entity_id":"SIM01", "batch_id":"SIM01",
                     "kit_slug":"hivepulse", "kit_version":version, "kit_doi":doi,
                     "operator_id":"REPLAY", "quality_flag":"OK", "data_origin":"SYNTHETIC",
                     "timestamp_utc":stamp.strftime("%Y-%m-%dT%H:%M:%SZ"), **metrics})
    columns = [key for key in rows[0] if key not in export.ENVELOPE]
    export.write_export(path, rows, columns)
    with path.open(encoding="utf8", newline="") as stream:
        saved = list(csv.DictReader(stream))
    assert len(saved) == len(rows)
    assert all(row["data_origin"] == "SYNTHETIC" for row in saved)
    assert len({row["timestamp_utc"] for row in saved}) == len(saved)
    verify(saved)
    print(len(saved), "synthetic rows checked after export")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run Python with assertions enabled")
    replay(Path(sys.argv[1]))
