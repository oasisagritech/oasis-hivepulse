# HivePulse: 3D-printable parts

Camera and light bracket for under a Langstroth bottom board, with a screw-down foot.

**Status:** CAD available: drafted in OpenSCAD and rendered to STL. Not sliced, printed or fit-checked.

Source: `tray_camera_mount.scad` (OpenSCAD 2021.01 or later). Board and sensor sizes are nominal: measure yours and edit the source before printing.

| File | Size X × Y × Z (mm) | Solid volume, before (cm³) | Revision 3 (cm³) | Saved |
|---|---|---|---|---|
| `stl/tray_camera_mount.stl` | 60 × 80 × 120 | 69.3 | 69.5 | see note |

**Revision 3 (2026-12-18):** the upright is now a truss: 8 mm rails with 4 mm diagonal struts at 45 degrees, so it still prints standing up with no support inside the openings. Rounded vertical edges, a chamfered bed edge, a camera shelf with rounded corners and a softened top edge, and two side gussets under the shelf that stay clear of the camera's view. The arm length (camera-to-tray distance), shelf and camera window are unchanged. Volumes are solid volumes; actual filament depends on infill. Checks: `parts_check.json` with the Oasis parts checker (`tools/parts_check/parts_check.py` in the oasisagritech-site repo).

3D view: https://oasisagritech.org/designs/hivepulse/

Licence: CERN-OHL-P-2.0 (hardware).

**Added 2026-12-22 (CAD only, not printed):** a foot with two 4.5 mm screw holes, to fix the bracket to the board that carries the tray, and a seat for a Raspberry Pi Camera Module 3 on a longer shelf, with room to tape a 16-LED ring underneath. From about 11 cm a standard Camera Module 3 sees roughly 15 cm of width, so it cannot photograph a 38 cm tray in one picture: the height or the lens has to change.
