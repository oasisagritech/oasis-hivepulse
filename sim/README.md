# HivePulse virtual build

HivePulse has no device code yet, so the virtual build tests the part that exists: the three
calculations in `src/hivepulse/core.py`. Simulated colonies hold their brood near 35 °C with daily
swings and the odd cold night; their mite drop grows through a 60-day season; their hum has a
fundamental between 190 and 280 Hz with harmonics. Modelled sensors read them, the readings go
through the kit's own functions, and the results are compared with what the true values give.

Nothing here is measured. It shows where the design is weak before parts are bought.

    python -m pytest -q          # includes sim/test_hive_mc.py
    python sim/hive_mc.py        # about a minute

## What it found (2026-12-08)

**1. Bug, fixed: the hum frequency was wrong on any recording longer than 0.2 s.**
`dominant_frequency` scanned 5 Hz steps over the whole recording in one piece. A DFT over T seconds
resolves 1/T Hz, so over the field protocol's 1-minute recording a hum that fell between two
scanned frequencies all but vanished, and a weaker harmonic that fell on one won. A 232.3 Hz hum
with a harmonic at 60% strength came back as 465 Hz from a 2 s recording. The function now cuts the
recording into blocks one step wide (0.2 s), windows each one and sums their energy. The same
inputs now give 230 Hz at every length, and a 1-minute recording at 8 kHz takes 6 s on a desktop
instead of 15 s. A test in `tests/test_core.py` covers it.

**2. The brood band is narrow, so sensor placement and accuracy dominate.** Share of time in the
34.5–35.5 °C band, 200 simulated colony-fortnights:

| Sensor | Mean error | 1 colony in 10 off by more than |
| --- | --- | --- |
| Perfect, in the brood | 0.5 points | 1.0 points |
| SHT31-class (±0.3 °C), in the brood | 11 points | 24 points |
| Same, one frame away from the brood (reads 0.5–2 °C low) | 71 points | 95 points |

A ±0.3 °C error is a third of the band. Report the mean brood temperature alongside the share,
check the sensor against a reference thermometer in a 35 °C water bath before fitting it, and fit it
in the brood frames, not above them or against the wall.

**3. The 3-day mite alert is limited by counting noise, not by the camera.** Daily drop is a
random count, so a 3-day mean of a colony truly dropping 2.5 mites a day reaches 3 about a third of
the time. Per day over a 60-day season:

| Count | False when shown | Missed |
| --- | --- | --- |
| Hand count on the tray, 3-day mean | 24% | 18% |
| Photo count (85% of mites found, 0.3 specks/day counted as mites), 3-day mean | 24% | 21% |
| Hand count, 7-day mean | 17% | 14% |
| Photo count, 7-day mean | 15% | 18% |

A 7-day window helps more than a better count. The alert should say it is a rough indicator and
suggest a sugar roll or alcohol wash to confirm.

**4. `dominant_frequency` reports the loudest tone, which is not always the colony's.**
- A small microphone that favours higher frequencies can make the second harmonic louder than the
  fundamental; with harmonics up to 1.5× the fundamental, 42% of recordings returned twice the hum
  frequency. Treat a jump to about double as a possible harmonic.
- A steady electrical tone picked up by the microphone cable wins once it is louder than the hum
  (100% of recordings at 1.5×). Record a minute before fitting the microphone in the hive: any
  peak in that recording is electrical, not bees.

## Assumptions

| Item | Value | Basis |
| --- | --- | --- |
| Brood temperature | set point 34.6–35.4 °C, daily swing ±0.1–0.5 °C, 0–2 cold nights of −0.5 to −1.5 °C | assumed |
| Temperature sensor | ±0.3 °C (uniform); one frame from the brood reads 0.5–2 °C low | about the SHT31's stated accuracy; placement offset assumed |
| Mite drop | 0.3–3 a day at the start, growing 0–3%/day; daily counts random (Poisson) | assumed |
| Photo count | 85% of fallen mites found, 0.3 specks a day counted as mites | assumed; no counting method is built yet |
| Hum | fundamental 190–280 Hz; second harmonic 0.3–0.8× (or up to 1.5×), third 0.3×; noise | assumed |
| Recording | 1 s at 4 kHz in the simulation | shortened for speed; the field protocol records 1 minute |

The band, the mite alert level and the scan settings are the kit's own values in `core.py`.
