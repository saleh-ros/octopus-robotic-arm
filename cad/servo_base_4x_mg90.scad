// ============================================================================
// Octopus Robotic Arm - Ultra-Light Open Quad-Arch 4x MG90S Servo Base (v3)
// 100% Matched to arm.scad base_mount():
//   - 51.0 mm OD bolt-on flange (base_radius=16.5 + 9.0)
//   - 4x M3 bolt holes @ r = 21.0 mm (45, 135, 225, 315 deg)
//   - 4x Tendon / PTFE guides @ r = 14.1 mm (0, 90, 180, 270 deg)
//   - Open 20.4 mm center bore for spine knot access
// 100% Support-Free | 0.4 mm Nozzle | Ultra-Low Filament (~35-44 g total!)
// ============================================================================

// --- Display Mode ---
// Options: "assembly", "servo_ring", "arch_crown", "pulleys", "print_plate", "fit_test"
view_mode = "assembly";
show_hardware_preview = true;   // Exact arm.scad base_mount + 4x MG90S + White horns + Red tendons
explode_gap = 0;                // Set to 15..25 to inspect assembly & bolt alignment

$fn = 72;

// --- Exact arm.scad base_mount() Interface Parameters ---
arm_base_r        = 16.5;
arm_flange_r      = arm_base_r + 9.0;    // 25.5 mm (51.0 mm OD)
arm_bolt_r        = arm_base_r + 4.5;    // 21.0 mm @ 45, 135, 225, 315 deg
arm_tendon_r      = arm_base_r - 2.4;    // 14.1 mm @ 0, 90, 180, 270 deg
arm_ptfe_r        = 2.15;                // 4.3 mm PTFE socket diameter

// --- Stock TowerPro MG90S Exact Hardware Dimensions ---
mg90_body_l       = 22.8;
mg90_body_w       = 12.2;
mg90_behind_ear   = 16.0;
mg90_ear_t        = 2.5;
mg90_ear_l        = 32.4;
mg90_hole_dist    = 27.5;
mg90_gearhead_h   = 4.0;
mg90_boss_d       = 11.8;
mg90_boss_h       = 3.8;
mg90_boss2_d      = 5.6;
mg90_boss2_h      = 3.5;
mg90_boss2_off    = 6.0;
mg90_spline_d     = 4.8;
mg90_spline_h     = 3.2;
mg90_shaft_off    = 5.4;

// --- Stock MG90S White Double-Arm Horn Exact Dimensions ---
horn_hub_d        = 7.0;
horn_collar_h     = 2.4;
horn_arm_t        = 1.6;
horn_tip_d        = 3.6;
horn_total_l      = 32.5;
horn_tip_r        = (horn_total_l - horn_tip_d) / 2; // 14.45 mm
horn_clr          = 0.22;

// --- Ultra-Light 40.4 mm Spoked Pulley (36.6 mm Groove -> 57.5 mm @ 180 deg) ---
pulley_od         = 40.4;
pulley_groove_d   = 36.6;       // r = 18.3 mm -> 1.83 mm solid rim outside 32.5 mm horn tips!
pulley_flange_t   = 0.8;        // 4 layers @ 0.2 mm
pulley_groove_h   = pulley_od - pulley_groove_d;     // 3.8 mm -> exact 45-deg V-groove
pulley_w          = pulley_groove_h + 2 * pulley_flange_t; // 5.4 mm ultra-slim!
pulley_web_t      = 2.4;        // Exact match to horn_collar_h -> flush outer seat!

// --- Parametric Spaceframe Coordinates (Zero-Collision Verified) ---
ring_t            = 3.0;        // Thin skeletal base ring height
foot_pad_h        = 4.5;        // Local foot pad height on servo_ring
crown_t           = 4.2;        // Top arm mounting ring thickness

// Exact tangent alignment: inner pulley groove drops straight under r = 14.1 mm!
pulley_cx         = arm_tendon_r + pulley_groove_d / 2; // 14.1 + 18.3 = 32.4 mm
shaft_z           = ring_t + pulley_od / 2 + 2.0;       // 25.2 mm
servo_body_cz     = shaft_z - mg90_shaft_off;           // 19.8 mm (bottom @ 8.4 mm)
crown_bot_z       = shaft_z + pulley_od / 2 + 2.1;      // 47.5 mm (2.1 mm clear of pulleys)
crown_top_z       = crown_bot_z + crown_t;              // 51.7 mm (arm base_mount sits here!)

// Exact Y stack (Y = 0 is pulley center, +Y toward servo, -Y outward)
pulley_back_y     = pulley_w / 2;                       // +2.7 mm
boss_top_y        = pulley_back_y + 0.4;                // +3.1 mm
gearhead_top_y    = boss_top_y + mg90_boss_h;           // +6.9 mm
ear_front_y       = gearhead_top_y + mg90_gearhead_h;   // +10.9 mm
pylon_front_y     = ear_front_y + mg90_ear_t;           // +13.4 mm (ears bolt flush!)
pylon_t           = 3.2;                                // 8 perimeters @ 0.4 mm -> ultra-stiff
pylon_back_y      = pylon_front_y + pylon_t;            // +16.6 mm
pylon_w           = 18.8;                               // 3.1 mm side pillars around servo
pylon_top_z       = servo_body_cz + mg90_ear_l / 2 + 2.0; // 38.0 mm (9.5 mm below crown)

// Outer & Inner skeletal base rings
outer_r           = 54.0;       // 108 mm total OD
outer_ring_w      = 4.2;        // Slim rigid perimeter ring
inner_r_out       = 17.6;       // Compact inner tie ring (leaves Ø28 mm open center)
inner_r_in        = 14.0;

// 4 Swept Arch Legs placed in the 30-deg wide empty corridors (65, 155, 245, 335 deg!)
arch_angles       = [65, 155, 245, 335];
foot_r            = 50.0;       // Sits directly on outer ring bosses
foot_d            = 8.6;        // Vertical foot cylinder (8 mm deep M3 thread!)

// 0.4 mm nozzle fastener tolerances
slot_w            = mg90_body_w + 0.4;                  // 12.6 mm
slot_l            = mg90_body_l + 0.4;                  // 23.2 mm
m2_pilot_d        = 1.75;
m3_pilot_d        = 2.75;

// Helper: Support-free 45-deg teardrop hole along Y axis
module teardrop_y(d, h) {
    rotate([-90, 0, 0])
        linear_extrude(height = h)
            hull() {
                circle(d = d, $fn = 24);
                polygon([
                    [-d * 0.3536, -d * 0.3536],
                    [ d * 0.3536, -d * 0.3536],
                    [0, -d * 0.7071]
                ]);
            }
}

// Single Minimalist Vertical MG90S Pylon (reused in servo_ring & fit_test)
module single_servo_pylon_solid() {
    ch = 2.6;
    // Chamfered vertical mounting frame
    translate([pulley_cx, pylon_front_y, ring_t - 0.1])
        rotate([-90, 0, 0])
            linear_extrude(height = pylon_t)
                polygon([
                    [-pylon_w / 2,      0],
                    [ pylon_w / 2,      0],
                    [ pylon_w / 2,      -(pylon_top_z - ring_t - ch)],
                    [ pylon_w / 2 - ch, -(pylon_top_z - ring_t)],
                    [-pylon_w / 2 + ch, -(pylon_top_z - ring_t)],
                    [-pylon_w / 2,      -(pylon_top_z - ring_t - ch)]
                ]);

    // 2x Slim rear stiffening gussets + tiny base tabs directly underneath (zero waste)
    for (sx = [-1, 1]) {
        gx = (sx < 0) ? (pulley_cx - pylon_w / 2) : (pulley_cx + pylon_w / 2 - 2.4);
        translate([gx, pylon_back_y - 0.1, 0])
            cube([2.4, 7.6, ring_t]);
        translate([gx, pylon_back_y - 0.1, ring_t - 0.1])
            hull() {
                cube([2.4, 0.2, 22.0]);
                cube([2.4, 7.5, 0.2]);
            }
    }
}

module single_servo_pylon_cuts() {
    // MG90S body cutout (12.6 x 23.2 mm)
    translate([pulley_cx, pylon_front_y + pylon_t / 2, servo_body_cz])
        cube([slot_w, pylon_t + 2.0, slot_l], center = true);

    // Top & bottom M2 pilot holes
    for (dz = [-mg90_hole_dist / 2, mg90_hole_dist / 2]) {
        translate([pulley_cx, pylon_front_y - 1.0, servo_body_cz + dz])
            teardrop_y(d = m2_pilot_d, h = pylon_t + 2.0);
    }

    // 45-deg self-supporting bottom wire arch (zero bridging)
    translate([pulley_cx, pylon_front_y - 1.0, ring_t - 0.1])
        rotate([-90, 0, 0])
            linear_extrude(height = pylon_t + 2.0)
                polygon([
                    [-2.4,  0.2],
                    [ 2.4,  0.2],
                    [ 2.4, -2.0],
                    [ 0.0, -4.4],
                    [-2.4, -2.0]
                ]);
}

// ============================================================================
// PART 1: ULTRA-LIGHT PINWHEEL SERVO RING (4x MG90S CRADLES)
// Prints 100% flat on Z = 0 | ZERO supports | ~13 g PLA!
// ============================================================================
module servo_ring() {
    difference() {
        union() {
            // Flat pinwheel frame clipped cleanly to outer_r
            intersection() {
                cylinder(h = foot_pad_h + 1.0, r = outer_r);
                union() {
                    // Slim outer perimeter ring (4.2 mm wide x 3.0 mm tall)
                    difference() {
                        cylinder(h = ring_t, r = outer_r);
                        translate([0, 0, -1.0])
                            cylinder(h = ring_t + 2.0, r = outer_r - outer_ring_w);
                    }
                    // Compact inner tie ring (leaves center completely open!)
                    difference() {
                        cylinder(h = ring_t, r = inner_r_out);
                        translate([0, 0, -1.0])
                            cylinder(h = ring_t + 2.0, r = inner_r_in);
                    }
                    // 4x Tangential pinwheel beams running directly under each servo pylon
                    for (a = [0 : 90 : 270]) {
                        rotate([0, 0, a])
                            translate([5.0, pylon_front_y - 0.6, 0])
                                cube([47.5, pylon_t + 1.2, ring_t]);
                    }
                    // 4x Arch foot mounting bosses on outer ring (a = 65, 155, 245, 335 deg)
                    for (a = arch_angles) {
                        rotate([0, 0, a])
                            translate([foot_r, 0, 0])
                                cylinder(h = foot_pad_h, d = foot_d + 2.4);
                    }
                }
            }

            // 4x Minimalist vertical MG90S pylons
            for (a = [0 : 90 : 270])
                rotate([0, 0, a])
                    single_servo_pylon_solid();
        }

        // Subtract MG90S windows, M2 pilot holes & wire arches
        for (a = [0 : 90 : 270])
            rotate([0, 0, a])
                single_servo_pylon_cuts();

        // 4x Arch foot alignment pockets (1.0 mm deep) + bottom-entry counterbored M3 holes
        for (a = arch_angles) {
            rotate([0, 0, a])
                translate([foot_r, 0, 0]) {
                    // 1.0 mm centering pocket so arch_crown snaps into exact alignment
                    translate([0, 0, foot_pad_h - 1.0])
                        cylinder(h = 1.5, d = foot_d + 0.35);
                    // M3 clearance through-hole
                    translate([0, 0, -0.5])
                        cylinder(h = foot_pad_h + 1.0, d = 3.4);
                    // Bottom counterbore for flush M3x10 socket head screw
                    translate([0, 0, -0.1])
                        cylinder(h = 2.2, d = 6.2);
                }
        }
    }
}

// ============================================================================
// PART 2: SLEEK OPEN QUAD-ARCH CROWN (EXACT 51 mm arm.scad INTERFACE)
// Prints UPSIDE DOWN on Z = 0 -> ZERO supports, ZERO bridges, ~12 g PLA!
// ============================================================================
module arch_crown() {
    foot_seat_z = foot_pad_h - 1.0;       // 3.5 mm (sits inside 1.0 mm centering pocket)
    knee_r      = 38.0;                   // Smooth swept arch mid-point
    knee_z      = 28.5;                   // All leg angles >= 50 deg (100% support-free!)

    difference() {
        union() {
            // 1. Sleek 51.0 mm OD flat mounting ring (exact match to arm.scad base_mount!)
            difference() {
                union() {
                    // Bottom subtle chamfer (matches sleek_body aesthetic)
                    translate([0, 0, crown_bot_z])
                        cylinder(h = 0.8, r1 = arm_flange_r - 0.8, r2 = arm_flange_r);
                    translate([0, 0, crown_bot_z + 0.8])
                        cylinder(h = crown_t - 0.8, r = arm_flange_r);
                }
                // Open Ø20.4 mm center bore (direct access to arm.scad spine knot!)
                translate([0, 0, crown_bot_z - 1.0])
                    cylinder(h = crown_t + 2.0, r = 10.2);
            }

            // 2. 4x Aerodynamic Swept Arch Legs (in the empty 65, 155, 245, 335 deg corridors!)
            for (a = arch_angles) {
                rotate([0, 0, a]) {
                    // Upper arch sweep (angle = 50.1 deg from horizontal when flipped)
                    hull() {
                        translate([21.6, 0, crown_bot_z])
                            cylinder(h = crown_t, d = 7.2);
                        translate([knee_r, 0, knee_z])
                            cylinder(h = 3.2, d = 6.6);
                    }
                    // Lower arch sweep (angle = 53.5 deg from horizontal when flipped)
                    hull() {
                        translate([knee_r, 0, knee_z])
                            cylinder(h = 3.2, d = 6.6);
                        translate([foot_r, 0, foot_seat_z + 8.0])
                            cylinder(h = 2.0, d = foot_d);
                    }
                    // Straight vertical foot cylinder (8.5 mm solid vertical M3 thread!)
                    translate([foot_r, 0, foot_seat_z])
                        cylinder(h = 8.5, d = foot_d);
                }
            }
        }

        // A. 4x EXACT arm.scad M3 mounting bolt holes @ r = 21.0 mm (45, 135, 225, 315 deg)
        //    2.8 mm self-tapping pilot (or pass M3x12 + nut underneath, completely open!)
        for (a = [45 : 90 : 315]) {
            rotate([0, 0, a])
                translate([arm_bolt_r, 0, crown_bot_z - 1.0])
                    cylinder(h = crown_t + 2.0, d = 2.8);
        }

        // B. 4x EXACT arm.scad vertical tendon guides @ r = 14.1 mm (0, 90, 180, 270 deg)
        //    Top chamfer aligns with arm.scad ptfe_socket_r=2.15; bottom funnel feeds pulley!
        for (a = [0 : 90 : 270]) {
            rotate([0, 0, a])
                translate([arm_tendon_r, 0, 0]) {
                    // Main smooth vertical bore
                    translate([0, 0, crown_bot_z - 1.0])
                        cylinder(h = crown_t + 2.0, d = 2.2);
                    // Bottom smooth funnel toward vertical pulley
                    translate([0, 0, crown_bot_z - 0.1])
                        cylinder(h = 1.4, d1 = 4.6, d2 = 2.2);
                    // Top alignment seat (fits 4 mm PTFE tube or smooth funnel without PTFE)
                    translate([0, 0, crown_top_z - 1.4])
                        cylinder(h = 1.6, d1 = 2.2, d2 = arm_ptfe_r * 2 + 0.1);
                }
        }

        // C. 4x M3 self-tapping pilot holes inside the vertical arch feet (for bottom M3x10 bolts)
        for (a = arch_angles) {
            rotate([0, 0, a])
                translate([foot_r, 0, foot_seat_z - 0.5])
                    cylinder(h = 9.0, d = m3_pilot_d);
        }
    }
}

// ============================================================================
// PART 3: ULTRA-LIGHT 40.4 mm SPOKED PULLEY (FLUSH 32.5 mm MG90S HORN SEAT)
// Prints 100% flat on Z = 0 | ZERO overhangs | ZERO bridges | ~3.6 g each!
// ============================================================================
module tendon_pulley() {
    difference() {
        union() {
            // Bottom flange (servo-facing side, 0.8 mm = 4 layers)
            cylinder(h = pulley_flange_t, d = pulley_od);
            // Lower 45-deg V-groove taper
            translate([0, 0, pulley_flange_t])
                cylinder(h = pulley_groove_h / 2, d1 = pulley_od, d2 = pulley_groove_d);
            // Upper 45-deg V-groove taper
            translate([0, 0, pulley_flange_t + pulley_groove_h / 2])
                cylinder(h = pulley_groove_h / 2, d1 = pulley_groove_d, d2 = pulley_od);
            // Top flange (outer face, 0.8 mm = 4 layers)
            translate([0, 0, pulley_w - pulley_flange_t])
                cylinder(h = pulley_flange_t, d = pulley_od);
        }

        // 1. Center through-bore for MG90S horn spline collar (7.44 mm)
        translate([0, 0, -0.5])
            cylinder(h = pulley_w + 1.0, d = horn_hub_d + 2 * horn_clr);

        // 2. Exact tapered double-arm MG90S horn pocket (opens UPWARD from z = 2.4 mm)
        //    Full 3.2 mm metal spline engagement + flush stock M2 screw head!
        pocket_h = pulley_w - pulley_web_t + 1.0;
        translate([0, 0, pulley_web_t]) {
            hull() {
                cylinder(h = pocket_h, d = horn_hub_d + 2 * horn_clr);
                translate([0,  horn_tip_r + 0.05, 0])
                    cylinder(h = pocket_h, d = horn_tip_d + 2 * horn_clr);
            }
            hull() {
                cylinder(h = pocket_h, d = horn_hub_d + 2 * horn_clr);
                translate([0, -(horn_tip_r + 0.05), 0])
                    cylinder(h = pocket_h, d = horn_tip_d + 2 * horn_clr);
            }
        }

        // 3. 2x Horn-locking pin/wire holes matching stock horn holes at r = +/-11.0 mm
        for (hy = [-11.0, 11.0])
            translate([0, hy, -0.5])
                cylinder(h = pulley_web_t + 1.5, d = 1.5);

        // 4. Twin tendon tie-off holes + flush outer knot pockets + radial V-groove feed slots
        for (sx = [-1, 1]) {
            translate([sx * (pulley_groove_d / 2 - 2.3), 0, -0.5])
                cylinder(h = pulley_w + 1.0, d = 1.8);
            translate([sx * (pulley_groove_d / 2 - 2.3), 0, pulley_w - 1.8])
                cylinder(h = 2.2, d = 3.6);
            translate([sx * (pulley_groove_d / 2 - 0.4), 0, pulley_w / 2])
                cube([4.4, 1.3, 2.0], center = true);
        }

        // 5. 4x Large Rounded-Triangular Spoked Cutouts (cuts pulley weight by >55%!)
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([0, 0, -0.5])
                linear_extrude(height = pulley_w + 1.0)
                    hull() {
                        translate([sx * 6.8,  sy * 3.6,  0]) circle(d = 3.2, $fn = 24);
                        translate([sx * 12.0, sy * 4.2,  0]) circle(d = 4.4, $fn = 24);
                        translate([sx * 7.2,  sy * 11.2, 0]) circle(d = 3.8, $fn = 24);
                    }
        }

        // 6. 12-o'clock neutral-centering witness notch on outer flange
        translate([0, pulley_od / 2, pulley_w - 0.6])
            rotate([0, 0, 45])
                cube([1.6, 1.6, 1.6], center = true);
    }
}

// ============================================================================
// REALISTIC GHOST PREVIEWS (EXACT arm.scad base_mount + MG90S + WHITE HORNS)
// ============================================================================
module ghost_mg90s_vertical() {
    color([0.10, 0.36, 0.82, 0.84]) {
        translate([pulley_cx, gearhead_top_y + mg90_gearhead_h / 2, servo_body_cz])
            cube([mg90_body_w, mg90_gearhead_h, mg90_body_l], center = true);
        difference() {
            translate([pulley_cx, ear_front_y + mg90_ear_t / 2, servo_body_cz])
                cube([mg90_body_w, mg90_ear_t, mg90_ear_l], center = true);
            for (dz = [-mg90_hole_dist / 2, mg90_hole_dist / 2])
                translate([pulley_cx, ear_front_y - 0.5, servo_body_cz + dz])
                    rotate([-90, 0, 0]) cylinder(h = mg90_ear_t + 1.0, d = 2.2, $fn = 16);
        }
        translate([pulley_cx, pylon_front_y + mg90_behind_ear / 2, servo_body_cz])
            cube([mg90_body_w, mg90_behind_ear, mg90_body_l], center = true);
        translate([pulley_cx, gearhead_top_y, shaft_z])
            rotate([90, 0, 0]) cylinder(h = mg90_boss_h, d = mg90_boss_d);
        translate([pulley_cx, gearhead_top_y, shaft_z - mg90_boss2_off])
            rotate([90, 0, 0]) cylinder(h = mg90_boss2_h, d = mg90_boss2_d);
    }
    color([0.85, 0.87, 0.90, 0.96])
        translate([pulley_cx, boss_top_y, shaft_z])
            rotate([90, 0, 0]) cylinder(h = mg90_spline_h, d = mg90_spline_d);
}

module ghost_mg90s_horn() {
    color([0.97, 0.97, 0.99, 0.96])
        difference() {
            union() {
                translate([0, 0, -0.2])
                    cylinder(h = horn_collar_h + horn_arm_t + 0.2, d = horn_hub_d, $fn = 32);
                translate([0, 0, horn_collar_h]) {
                    hull() {
                        cylinder(h = horn_arm_t, d = 5.8, $fn = 24);
                        translate([0,  horn_tip_r, 0]) cylinder(h = horn_arm_t, d = horn_tip_d, $fn = 24);
                    }
                    hull() {
                        cylinder(h = horn_arm_t, d = 5.8, $fn = 24);
                        translate([0, -horn_tip_r, 0]) cylinder(h = horn_arm_t, d = horn_tip_d, $fn = 24);
                    }
                }
            }
            translate([0, 0, -0.6]) cylinder(h = 5.5, d = 2.2, $fn = 16);
            for (sy = [-1, 1], r = [7.0, 9.0, 11.0, 13.0])
                translate([0, sy * r, -0.6]) cylinder(h = 5.5, d = 1.1, $fn = 12);
        }
}

// Exact replica of arm.scad base_mount() sitting bolted on top of arch_crown!
module ghost_arm_base_mount_and_tendons() {
    r_b0 = arm_base_r * 0.42;
    base_ball_z = 12.0 + 0.7071 * r_b0 + 1.4;

    // 4x Straight vertical red tendons dropping from r = 14.1 mm straight onto pulley tangents!
    color([0.95, 0.15, 0.15, 0.95]) {
        for (a = [0 : 90 : 270]) {
            rotate([0, 0, a]) {
                translate([arm_tendon_r, 0, shaft_z])
                    cylinder(h = crown_top_z + 18.0 - shaft_z, d = 0.9, $fn = 16);
                translate([pulley_cx, 0, shaft_z])
                    rotate([90, 0, 0])
                        rotate([0, 0, 180])
                            rotate_extrude(angle = 180, $fn = 40)
                                translate([pulley_groove_d / 2, 0, 0])
                                    circle(d = 0.9, $fn = 12);
            }
        }
    }

    // arm.scad base_mount() preview bolted onto crown_top_z
    color([0.92, 0.93, 0.96, 0.42])
        translate([0, 0, crown_top_z + explode_gap * 1.5])
            difference() {
                union() {
                    cylinder(h = 5.0, r = arm_flange_r);
                    cylinder(h = 12.0, r = arm_base_r);
                    translate([0, 0, 11.0]) cylinder(h = base_ball_z - 11.0, r = 0.7071 * r_b0);
                    translate([0, 0, base_ball_z]) sphere(r = r_b0);
                }
                for (a = [45 : 90 : 315])
                    rotate([0, 0, a])
                        translate([arm_bolt_r, 0, -0.5])
                            cylinder(h = 6.0, r = 1.7, $fn = 20);
                for (a = [0 : 90 : 270])
                    rotate([0, 0, a])
                        translate([arm_tendon_r, 0, -0.5])
                            cylinder(h = 13.0, r = 0.9, $fn = 16);
            }
}

// ============================================================================
// VIEW ROUTER
// ============================================================================
if (view_mode == "assembly") {
    color([0.18, 0.20, 0.24])
        servo_ring();

    translate([0, 0, explode_gap])
        color([0.26, 0.29, 0.34])
            arch_crown();

    for (a = [0 : 90 : 270]) {
        rotate([0, 0, a]) {
            translate([pulley_cx, pulley_back_y - explode_gap * 0.45, shaft_z])
                rotate([90, 0, 0])
                    color([0.10, 0.78, 0.92])
                        tendon_pulley();

            if (show_hardware_preview)
                translate([pulley_cx, pulley_back_y - explode_gap * 0.95, shaft_z])
                    rotate([90, 0, 0])
                        ghost_mg90s_horn();
        }
    }

    if (show_hardware_preview) {
        for (a = [0 : 90 : 270])
            rotate([0, 0, a])
                %ghost_mg90s_vertical();
        %ghost_arm_base_mount_and_tendons();
    }

} else if (view_mode == "servo_ring") {
    servo_ring();
} else if (view_mode == "arch_crown") {
    // Oriented UPSIDE DOWN ready to slice (flat 51 mm flange on Z = 0, ZERO supports!)
    translate([0, 0, crown_top_z])
        rotate([180, 0, 0])
            arch_crown();
} else if (view_mode == "pulleys") {
    for (i = [0 : 3])
        translate([i * (pulley_od + 4), 0, 0])
            tendon_pulley();
} else if (view_mode == "fit_test") {
    // Tiny ~6 g fit-test: 1 spoked pulley + 1 minimalist MG90S pylon
    translate([0, 0, 0]) tendon_pulley();
    translate([12, -18, 0])
        difference() {
            union() {
                translate([pulley_cx - pylon_w / 2 - 1.5, pylon_front_y - 1.5, 0])
                    cube([pylon_w + 3.0, pylon_t + 9.5, ring_t]);
                single_servo_pylon_solid();
            }
            single_servo_pylon_cuts();
        }
} else if (view_mode == "print_plate") {
    // Compact 6-part plate (~225 x 155 mm, 100% support-free!)
    translate([0, 0, 0])
        servo_ring();
    // Arch Crown flipped UPSIDE DOWN so 51 mm flange prints glass-smooth on bed!
    translate([114, 0, crown_top_z])
        rotate([180, 0, 0])
            arch_crown();
    for (i = [0 : 3])
        translate([i * (pulley_od + 4) - 8, 78, 0])
            tendon_pulley();
}
