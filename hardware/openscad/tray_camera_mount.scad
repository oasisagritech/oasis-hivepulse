// HivePulse: bracket that holds the camera and light under a Langstroth bottom board, looking at the sticky tray
// CAD drafted. Rendered to STL; not sliced or printed. Check every dimension against the real part first.
tray_w = 380;    // mm, sticky tray width (measure yours)
cam_w = 25; cam_h = 24;
arm = 120;       // mm, distance from camera to tray (adjust for the lens field of view)
module bracket() {
  difference() {
    union() {
      cube([60, 8, arm]);
      translate([0, -30, arm - 8]) cube([60, 38, 8]);
    }
    translate([30 - (cam_w-6)/2, -20, arm - 9]) cube([cam_w-6, cam_h-6, 10]);
  }
}
bracket();
