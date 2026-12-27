render_mode        = "print_plate";
num_segments       = 15;
base_radius        = 16.5;
tip_radius         = 9.5;
body_h_base        = 13.5;
body_h_tip         = 9.5;
ball_ratio         = 0.42;
neck_extra_gap     = 1.4;
clearance          = 0.25;
anti_twist_spine   = true;
spine_r            = 1.6;
spine_flare        = 0.7;
tendon_edge_margin = 2.4;
tendon_r           = 0.85;
tendon_flare       = 0.4;
base_flange_h      = 5.0;
base_body_h        = 12.0;
ptfe_socket_r      = 2.15;
ptfe_socket_d      = 4.5;
m3_clear_r         = 1.7;
tip_cap_h          = 13.0;

$fn = 32;

function r_outer_at(idx)  = base_radius - (base_radius - tip_radius) * (idx / num_segments);
function body_h_at(idx)   = body_h_base - (body_h_base - body_h_tip) * (idx / num_segments);
function r_ball_at(idx)   = r_outer_at(idx) * ball_ratio;
function r_tendon_at(idx) = r_outer_at(idx) - tendon_edge_margin;
function seg_ball_z(idx)  = body_h_at(idx) + 0.7071 * r_ball_at(idx + 1) + neck_extra_gap;
base_ball_z = base_body_h + 0.7071 * r_ball_at(0) + neck_extra_gap;

module self_supporting_socket(r_ball) {
    R_s = r_ball + clearance;
    z45 = 0.7071 * R_s;
    union() {
        sphere(r = R_s);
        translate([0, 0, z45]) cylinder(h = z45, r1 = z45, r2 = 0);
        translate([0, 0, -0.3]) cylinder(h = 0.7, r1 = R_s + 0.35, r2 = R_s);
    }
}

module neck_and_ball(r_ball, z_body, z_c) {
    r_neck = 0.7071 * r_ball;
    z_tang = z_c - r_neck;
    union() {
        translate([0, 0, z_body - 1.0]) cylinder(h = (z_tang - z_body) + 1.1, r = r_neck);
        translate([0, 0, z_body - 0.1])
            cylinder(h = min(1.2, max(0.2, z_tang - z_body)),
                     r1 = r_neck + min(1.2, max(0.2, z_tang - z_body)), r2 = r_neck);
        translate([0, 0, z_c]) sphere(r = r_ball);
    }
}

module spine_profile_2d(r) {
    if (anti_twist_spine) offset(r = r * 0.3) square(r * 1.4, center = true);
    else circle(r = r);
}

module central_spine_bore(z_total, z_sock_top) {
    translate([0, 0, -0.5]) linear_extrude(height = z_total + 1.5) spine_profile_2d(spine_r);
    translate([0, 0, z_total - 2.2]) cylinder(h = 2.6, r1 = spine_r, r2 = spine_r + spine_flare);
    if (z_sock_top > 0)
        translate([0, 0, z_sock_top - 1.2]) cylinder(h = 2.0, r1 = spine_r + spine_flare, r2 = spine_r);
}

module hourglass_tendon_channel(r_bot, r_top, z_h) {
    z_mid = z_h * 0.5;
    r_mid = (r_bot + r_top) * 0.5;
    hull() {
        translate([r_bot, 0, -0.4]) cylinder(h = 0.4, r = tendon_r + tendon_flare);
        translate([r_mid, 0, z_mid - 0.2]) cylinder(h = 0.4, r = tendon_r);
    }
    hull() {
        translate([r_mid, 0, z_mid - 0.2]) cylinder(h = 0.4, r = tendon_r);
        translate([r_top, 0, z_h + 0.4]) cylinder(h = 0.4, r = tendon_r + tendon_flare);
    }
}

module sleek_body(r_bot, r_top, h) {
    ch = 0.7; g_d = 0.45; z_m = h * 0.5; r_m = (r_bot + r_top) * 0.5;
    rotate_extrude()
        polygon([
            [0, 0], [r_bot - ch, 0], [r_bot, ch],
            [r_m + (r_bot - r_m) * 0.25, z_m - 1.1],
            [r_m - g_d, z_m - 0.5], [r_m - g_d, z_m + 0.5],
            [r_m - (r_m - r_top) * 0.25, z_m + 1.1],
            [r_top, h - ch], [r_top - ch, h], [0, h]
        ]);
}

module vertebra(idx) {
    r_bot = r_outer_at(idx); r_top = r_outer_at(idx + 0.5);
    bh = body_h_at(idx); r_b_bot = r_ball_at(idx); r_b_top = r_ball_at(idx + 1);
    z_c = seg_ball_z(idx); z_top_max = z_c + r_b_top;
    z_sock_t = 1.4142 * (r_b_bot + clearance) - spine_r;
    r_t_bot = r_tendon_at(idx); r_t_top = r_tendon_at(idx + 0.5);
    difference() {
        union() {
            sleek_body(r_bot, r_top, bh);
            neck_and_ball(r_b_top, bh, z_c);
        }
        self_supporting_socket(r_b_bot);
        for (a = [0, 90, 180, 270]) rotate([0, 0, a]) hourglass_tendon_channel(r_t_bot, r_t_top, bh);
        central_spine_bore(z_top_max, z_sock_t);
        translate([r_bot - 0.2, 0, bh * 0.22]) sphere(r = 0.55);
    }
}

module base_mount() {
    r_flange = base_radius + 9.0; r_bolt = base_radius + 4.5;
    r_b0 = r_ball_at(0); r_t = r_tendon_at(0); z_top_max = base_ball_z + r_b0;
    difference() {
        union() {
            cylinder(h = base_flange_h, r = r_flange);
            sleek_body(base_radius, base_radius, base_body_h);
            neck_and_ball(r_b0, base_body_h, base_ball_z);
        }
        for (a = [45, 135, 225, 315]) rotate([0, 0, a]) translate([r_bolt, 0, -0.5]) cylinder(h = base_flange_h + 1.0, r = m3_clear_r);
        for (a = [0, 90, 180, 270]) rotate([0, 0, a]) {
            hourglass_tendon_channel(r_t, r_t, base_body_h);
            translate([r_t, 0, -0.2]) cylinder(h = ptfe_socket_d + 0.2, r = ptfe_socket_r);
        }
        central_spine_bore(z_top_max, 0);
        translate([0, 0, -0.2]) cylinder(h = 3.5, r = 3.6);
    }
}

module tip_cap() {
    r_bot = r_outer_at(num_segments); r_top = r_bot * 0.84;
    r_b = r_ball_at(num_segments); r_t = r_tendon_at(num_segments);
    difference() {
        sleek_body(r_bot, r_top, tip_cap_h);
        self_supporting_socket(r_b);
        for (a = [0, 90, 180, 270]) rotate([0, 0, a]) {
            translate([r_t, 0, -0.5]) cylinder(h = tip_cap_h + 1.0, r = tendon_r);
            translate([r_t, 0, tip_cap_h - 4.8]) cylinder(h = 5.2, r = 2.1);
        }
        translate([0, 0, -0.5]) linear_extrude(height = 1.4142 * (r_b + clearance) + 2.5) spine_profile_2d(spine_r);
        translate([0, 0, tip_cap_h - 5.5]) cylinder(h = 5.8, r = 1.45);
    }
}

step = base_radius * 2 + 6;
cols = 5;
translate([0, -step - 8, 0]) base_mount();
translate([step + 6, -step - 8, 0]) tip_cap();
for (i = [0 : num_segments - 1]) {
    translate([(i % cols) * step, floor(i / cols) * step, 0]) vertebra(i);
}
