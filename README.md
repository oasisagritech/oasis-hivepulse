# HivePulse

**Concept (TRL 2)** · Hive summaries and CSV export: software checked on synthetic data only ([checks and limits](SOFTWARE-EVIDENCE.md)). No physical build, real data or field trial yet.

HivePulse is a beehive monitor. A temperature and humidity sensor in the brood box checks whether the nest stays near 34.5 to 35.5 degC. A microphone listens to the colony hum. A camera under the bottom board photographs the sticky tray once a day so fallen Varroa mites can be counted. Optional add-ons, not in the base kit, are a hive weight scale and a wall vibration pickup. Bee counts at the entrance are left out to keep cost and power low.

**Stage: concept. No physical build, no real data, no field trial yet.** All numbers in the tests are made up to check the arithmetic. Part prices are given where a source was found; the sticky tray, battery and charge controller, optional hive scale and optional vibration pickup still need a quote. The OpenSCAD file has been rendered but not sliced or printed.

## Contents
- `src/hivepulse/core.py` - the calculation
- `src/hivepulse/export.py` - writes the shared Oasis export format (checked by [oasis-discovery](https://github.com/oasisagritech/oasis-discovery))
- `bom/parts_list.csv` - parts, with prices where a source was found
- `hardware/openscad/tray_camera_mount.scad` - editable mount, CAD rendered only
- `hardware/wiring.md` - how the parts connect
- `docs/FIELD_PROTOCOL.md` - how to run a first honest test
- `tests/` - `pytest -q`
- `sim/` - virtual build: simulated colonies run through the calculations, with findings (`sim/README.md`)

## Known limits
- Numbers marked 'owner design value' come from the owner's spec and have not been validated in any field or bench test.
- The mite alert level (3 per day) is the owner design value; mite-drop thresholds in the literature depend on season and method, and daily drop is only a rough indicator.
- Automatic mite counting from a tray photo has not been built or tested; the repo only supplies the arithmetic for a count you enter, and a first test is a hand count against the photo.
- The link between hum pitch, or brood temperature changes, and swarming or queenlessness is untested here, so the code only reports numbers and never says a hive is about to swarm.
- Opening a hive to install sensors disturbs the colony; do it at a suitable time.
- Nothing has been built or measured yet.

Author: Hicham Haddad (ORCID 0009-0006-3958-1190), Oasis Agritech. Works offline; no cloud service.

## Cite
Haddad H. (2026). HivePulse v0.2.0 [Software]. Oasis Agritech. https://doi.org/10.5281/zenodo.24876759

## License

- Software: MIT, see [LICENSE](LICENSE).
- Hardware design (the CAD in [hardware/](hardware/) and the parts list in [bom/](bom/)): CERN Open Hardware Licence Version 2, Permissive (CERN-OHL-P-2.0), see [LICENSE-HARDWARE.txt](LICENSE-HARDWARE.txt).
- Documentation (this README and the other written guides, protocols and data sheets): Creative Commons Attribution 4.0 (CC BY 4.0), see [LICENSE-DOCS.txt](LICENSE-DOCS.txt).

## 3D-printable parts

OpenSCAD source and STL files are in [`hardware/openscad/`](hardware/openscad/). [Turn them in 3D](https://oasisagritech.org/designs/hivepulse/). CAD only: not yet sliced, printed or fit-checked.
