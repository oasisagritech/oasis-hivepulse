// HivePulse: bracket that holds the camera and light under a Langstroth bottom board, looking at the sticky tray
// CAD drafted. Rendered to STL; not sliced or printed. Check every dimension against the real part first.
// Revision 3 (2026-12-18): trussed upright (45-degree struts, so it still prints standing without
// support inside the windows), rounded edges, side gussets under the camera shelf. Same arm length,
// shelf and camera window.

// ---------- material profile: https://oasisagritech.org/designs/print-guide/ ----------
// Starting values, not print-tested. Export mating parts with the same profile.
material_profile = "PLA_BENCH";  // "PLA_BENCH" (geometry as drawn) | "PETG_FIELD" | "ASA_FIELD"
shrink_comp = -1;                // added size in percent; -1 = profile value (ASA 0.3, others 0)
fit_clearance = -1;              // added radial clearance in mm on sliding and snap fits; -1 = profile value
mat_shrink = shrink_comp >= 0 ? shrink_comp : material_profile == "ASA_FIELD" ? 0.3 : 0;
mat_fit = fit_clearance >= 0 ? fit_clearance : material_profile == "ASA_FIELD" ? 0.2 : material_profile == "PETG_FIELD" ? 0.1 : 0;
assert(material_profile == "PLA_BENCH" || material_profile == "PETG_FIELD" || material_profile == "ASA_FIELD", "unknown material_profile");
module mat_scale() { scale((1 + mat_shrink / 100) * [1, 1, 1]) children(); }
tray_w = 380;    // mm, sticky tray width (measure yours)
cam_w = 25; cam_h = 24;
arm = 165;       // mm, shelf height: puts a Camera Module 3 Wide about 16 cm above the tray, wide enough for 38 cm
eps = 0.05;
lens_y = -110;   // far enough forward that the upright stays out of the picture;    // camera axis; a 16-LED ring (44.5 mm outside) is taped under the shelf around it
$fn = 48;
module rr2d(w, d, r) {   // rounded rectangle, centred (hull of four circles)
  rr = min(r, w/2, d/2);
  hull() for (sx = [-1, 1], sy = [-1, 1]) translate([sx*(w/2 - rr), sy*(d/2 - rr)]) circle(r = rr);
}
module truss_windows_2d() {   // in (x, z): openings between 8 mm rails and 4 mm diagonal struts
  rail = 8; z0 = 12; s = 4;
  offset(r = 2) offset(delta = -2) difference() {
    intersection() {
      translate([rail, z0]) square([60 - 2*rail, arm]);
      polygon([[rail, z0], [60 - rail, z0], [60 - rail, 82], [30, 104], [rail, 82]]);
    }
    for (l = [[1, 4], [-1, 64], [1, 48], [-1, 108]])      // lines z = m*x + c
      translate([0, l[1]]) rotate(l[0] * 45) translate([-100, -s*sqrt(2)/2 / sqrt(2)]) square([300, s]);
  }
}
module bracket() {
  difference() {
    union() {
      // upright: rounded edges, 0.6 mm chamfer on the bed edge
      hull() {
        translate([30, 4, 0]) linear_extrude(height = eps) rr2d(58.8, 6.8, 2.4);
        translate([30, 4, 0.6]) linear_extrude(height = arm - 0.6) rr2d(60, 8, 3);
      }
      // foot flange: screws down to the board that carries the tray, on the side away from the camera
      translate([0, 4, 0]) linear_extrude(height = 5) hull() {
        square([60, 2]);
        for (x = [5, 55]) translate([x, 21]) circle(r = 5);
      }
      // camera shelf: rounded corners, softened top edge
      translate([0, 0, arm - 8]) hull() {
        linear_extrude(height = 8 - 0.8) shelf2d(0);
        linear_extrude(height = 8) shelf2d(0.8);
      }
      // gussets under the shelf, at the sides (clear of the camera's view)
      for (x = [3, 54]) translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(height = 3)
        difference() { polygon([[0.5, arm - 8 + eps], [lens_y - 16, arm - 8 + eps], [0.5, arm - 8 - (16.5 - lens_y)]]); offset(delta = -9) polygon([[0.5, arm - 8 + eps], [lens_y - 16, arm - 8 + eps], [0.5, arm - 8 - (16.5 - lens_y)]]); }   // triangular window
    }
    // Raspberry Pi Camera Module 3 Wide (from its mechanical drawing): lens window, four M2 pilots 21 x 12.5,
    // and a relief under the flex. The board sits on top of the shelf, lens down, ribbon toward the upright.
    translate([12, lens_y + 27, arm - 9]) cube([36, -lens_y - 39, 10]);      // lightening window behind the ring
    translate([30, lens_y, 0]) {
      translate([-6, -6, arm - 9]) cube([12, 12, 10]);
      translate([-5, -13, arm - 1.5]) cube([10, 7.2, 3]);
      for (x = [-10.5, 10.5], y = [0, -12.4]) translate([x, y, arm - 9]) cylinder(d = 1.8, h = 10);
    }
    for (x = [14, 46]) translate([x, 19, -1]) cylinder(d = 4.5, h = 8);     // wood screws
    translate([0, 10, 0]) rotate([90, 0, 0]) linear_extrude(height = 12) truss_windows_2d();
  }
}
module shelf2d(k) {   // plan of the shelf, y from -30 to 8, inset by k
  hull() {
    for (x = [6, 54]) translate([x, lens_y - 18]) circle(r = 6 - k);
    for (x = [3, 57]) translate([x, 5]) circle(r = 3 - k);
  }
}
mat_scale() bracket();
