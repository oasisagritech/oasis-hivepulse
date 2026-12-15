# HivePulse · software checks

15 December 2026 · Stage: Concept (TRL 2). These are software checks on synthetic data, not a hardware or field result.

**Tested function** — Hive summaries and CSV export. All inputs are synthetic.

## Result

12 automated tests passed. The test recovered a generated 225 Hz component, checked temperatures and waited three days before applying the count rule. The existing model also ran 50 repeats per setting with seed 20261215.

## Repeat the run

Run from this project directory using Python 3.13 and pytest. Use NumPy for sensor models and signal simulations, Pillow for AquaGreen, Node.js for browser parity and Drumline, and a C++17 compiler for firmware replay. The combined package includes the tested versions.

```
python -m pytest -q
python sim/replay_export.py synthetic-export.csv
python sim/hive_mc.py --runs 50 --seed 20261215 --output model.json
```

## Evidence still needed

Verify the acoustic source and compare image counts with manually inspected trays.

Base revision before this release: [7d442e1085](https://github.com/oasisagritech/oasis-hivepulse/commit/7d442e10858f588daca089bf8a87eb54cb96df8b). See [test log](software-evidence/run.txt).
