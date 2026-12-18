// HivePulse: bracket that holds the camera and light under a Langstroth bottom board, looking at the sticky tray
// CAD drafted. Rendered to STL; not sliced or printed. Check every dimension against the real part first.
// Revision 3 (2026-12-18): trussed upright (45-degree struts, so it still prints standing without
// support inside the windows), rounded edges, side gussets under the camera shelf. Same arm length,
// shelf and camera window.
tray_w = 380;    // mm, sticky tray width (measure yours)
cam_w = 25; cam_h = 24;
arm = 120;       // mm, distance from camera to tray (adjust for the lens field of view)
eps = 0.05;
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
      // camera shelf: rounded corners, softened top edge
      translate([0, 0, arm - 8]) hull() {
        linear_extrude(height = 8 - 0.8) shelf2d(0);
        linear_extrude(height = 8) shelf2d(0.8);
      }
      // gussets under the shelf, at the sides (clear of the camera's view)
      for (x = [3, 54]) translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(height = 3)
        polygon([[0.5, arm - 8 + eps], [-27, arm - 8 + eps], [0.5, arm - 8 - 27.5]]);
    }
    translate([30 - (cam_w-6)/2, -20, arm - 9]) cube([cam_w-6, cam_h-6, 10]);
    translate([0, 10, 0]) rotate([90, 0, 0]) linear_extrude(height = 12) truss_windows_2d();
  }
}
module shelf2d(k) {   // plan of the shelf, y from -30 to 8, inset by k
  hull() {
    for (x = [6, 54]) translate([x, -24]) circle(r = 6 - k);
    for (x = [3, 57]) translate([x, 5]) circle(r = 3 - k);
  }
}
bracket();
