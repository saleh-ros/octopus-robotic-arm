#!/usr/bin/env python3
"""Procedural URDF generator for the 4-servo quad-arch octopus robotic arm.
Uses exact STL meshes exported from cad/servo_base_4x_mg90.scad and cad/arm.scad.
"""
import math
from pathlib import Path

PKG_DIR  = Path(__file__).resolve().parent.parent
URDF_DIR = PKG_DIR / "urdf"
PKG_URI  = "package://octopus_arm_description/meshes"

# --- Exact geometry constants matching cad/arm.scad ---
NUM_SEGMENTS   = 15
BASE_RADIUS    = 16.5
TIP_RADIUS     = 9.5
BODY_H_BASE    = 13.5
BODY_H_TIP     = 9.5
BALL_RATIO     = 0.42
NECK_EXTRA_GAP = 1.4
BASE_BODY_H    = 12.0

# --- Exact geometry constants matching cad/servo_base_4x_mg90.scad (v3) ---
CROWN_TOP_Z    = 51.7   # mm (arm base_mount flange sits flush here)
PULLEY_CX      = 32.4   # mm
SHAFT_Z        = 25.2   # mm
PULLEY_BACK_Y  = 2.7    # mm (pulley_w / 2)

SERVO_NAMES = ["servo_0_xp", "servo_1_yp", "servo_2_xm", "servo_3_ym"]
JOINT_LIMIT = 0.26      # rad per pitch/roll axis (~14.9 deg per ball joint)


def r_outer_at(idx: float) -> float:
    return BASE_RADIUS - (BASE_RADIUS - TIP_RADIUS) * (idx / NUM_SEGMENTS)


def body_h_at(idx: float) -> float:
    return BODY_H_BASE - (BODY_H_BASE - BODY_H_TIP) * (idx / NUM_SEGMENTS)


def r_ball_at(idx: float) -> float:
    return r_outer_at(idx) * BALL_RATIO


def seg_ball_z_m(idx: int) -> float:
    return (body_h_at(idx) + 0.7071 * r_ball_at(idx + 1) + NECK_EXTRA_GAP) / 1000.0


def base_ball_z_m() -> float:
    return (BASE_BODY_H + 0.7071 * r_ball_at(0) + NECK_EXTRA_GAP) / 1000.0


def build_main_urdf() -> str:
    lines = [
        '<?xml version="1.0"?>',
        '<robot name="octopus_robotic_arm">',
        '',
        '  <!-- Materials -->',
        '  <material name="dark_frame"><color rgba="0.18 0.20 0.24 1.0"/></material>',
        '  <material name="arch_grey"><color rgba="0.28 0.31 0.36 1.0"/></material>',
        '  <material name="servo_blue"><color rgba="0.10 0.38 0.84 1.0"/></material>',
        '  <material name="pulley_cyan"><color rgba="0.08 0.78 0.92 1.0"/></material>',
        '  <material name="horn_white"><color rgba="0.96 0.96 0.98 1.0"/></material>',
        '  <material name="arm_silver"><color rgba="0.86 0.88 0.92 1.0"/></material>',
        '  <material name="arm_dark"><color rgba="0.72 0.76 0.82 1.0"/></material>',
        '  <material name="tip_gold"><color rgba="0.92 0.72 0.18 1.0"/></material>',
        '',
        '  <!-- Base Link: Quad-Arch Spaceframe + 4x MG90S Servo Bodies -->',
        '  <link name="base_link">',
        '    <visual name="servo_ring">',
        '      <origin xyz="0 0 0" rpy="0 0 0"/>',
        f'      <geometry><mesh filename="{PKG_URI}/servo_ring.stl" scale="0.001 0.001 0.001"/></geometry>',
        '      <material name="dark_frame"/>',
        '    </visual>',
        '    <visual name="arch_crown">',
        '      <origin xyz="0 0 0" rpy="0 0 0"/>',
        f'      <geometry><mesh filename="{PKG_URI}/arch_crown.stl" scale="0.001 0.001 0.001"/></geometry>',
        '      <material name="arch_grey"/>',
        '    </visual>',
    ]

    # 4 static MG90S servo bodies at 0, 90, 180, 270 deg
    for i in range(4):
        yaw = i * (math.pi / 2.0)
        lines += [
            f'    <visual name="mg90s_body_{i}">',
            f'      <origin xyz="0 0 0" rpy="0 0 {yaw:.6f}"/>',
            f'      <geometry><mesh filename="{PKG_URI}/mg90s_servo.stl" scale="0.001 0.001 0.001"/></geometry>',
            '      <material name="servo_blue"/>',
            '    </visual>',
        ]
    lines += ['  </link>', '']

    # 4 spinning winch pulleys + white double-arm MG90S horns
    for i, sname in enumerate(SERVO_NAMES):
        yaw = i * (math.pi / 2.0)
        px = (PULLEY_CX / 1000.0) * math.cos(yaw)
        py = (PULLEY_CX / 1000.0) * math.sin(yaw)
        pz = SHAFT_Z / 1000.0
        pby = PULLEY_BACK_Y / 1000.0
        lines += [
            f'  <joint name="{sname}" type="revolute">',
            '    <parent link="base_link"/>',
            f'    <child link="pulley_{i}_link"/>',
            f'    <origin xyz="{px:.6f} {py:.6f} {pz:.6f}" rpy="0 0 {yaw:.6f}"/>',
            '    <axis xyz="0 -1 0"/>',
            '    <limit lower="-1.5708" upper="1.5708" effort="2.0" velocity="6.0"/>',
            '  </joint>',
            f'  <link name="pulley_{i}_link">',
            '    <visual name="pulley_mesh">',
            f'      <origin xyz="0 {pby:.6f} 0" rpy="{math.pi/2:.6f} 0 0"/>',
            f'      <geometry><mesh filename="{PKG_URI}/tendon_pulley.stl" scale="0.001 0.001 0.001"/></geometry>',
            '      <material name="pulley_cyan"/>',
            '    </visual>',
            '    <visual name="horn_mesh">',
            f'      <origin xyz="0 {pby:.6f} 0" rpy="{math.pi/2:.6f} 0 0"/>',
            f'      <geometry><mesh filename="{PKG_URI}/mg90s_horn.stl" scale="0.001 0.001 0.001"/></geometry>',
            '      <material name="horn_white"/>',
            '    </visual>',
            '  </link>',
            '',
        ]

    # Arm base_mount bolted flush on top of arch_crown (Z = 51.7 mm)
    lines += [
        '  <joint name="base_mount_fixed" type="fixed">',
        '    <parent link="base_link"/>',
        '    <child link="arm_base_mount_link"/>',
        f'    <origin xyz="0 0 {CROWN_TOP_Z / 1000.0:.6f}" rpy="0 0 0"/>',
        '  </joint>',
        '  <link name="arm_base_mount_link">',
        '    <visual>',
        '      <origin xyz="0 0 0" rpy="0 0 0"/>',
        f'      <geometry><mesh filename="{PKG_URI}/base_mount.stl" scale="0.001 0.001 0.001"/></geometry>',
        '      <material name="arm_dark"/>',
        '    </visual>',
        '  </link>',
        '',
    ]

    # 15 articulated ball-and-socket vertebrae (each: pitch around Y, roll around X)
    parent_link = "arm_base_mount_link"
    for i in range(NUM_SEGMENTS):
        z_off = base_ball_z_m() if i == 0 else seg_ball_z_m(i - 1)
        mat = "arm_silver" if (i % 2 == 0) else "arm_dark"
        lines += [
            f'  <joint name="seg_{i}_pitch" type="revolute">',
            f'    <parent link="{parent_link}"/>',
            f'    <child link="seg_{i}_mid"/>',
            f'    <origin xyz="0 0 {z_off:.6f}" rpy="0 0 0"/>',
            '    <axis xyz="0 1 0"/>',
            f'    <limit lower="{-JOINT_LIMIT}" upper="{JOINT_LIMIT}" effort="1.0" velocity="4.0"/>',
            '  </joint>',
            f'  <link name="seg_{i}_mid"/>',
            f'  <joint name="seg_{i}_roll" type="revolute">',
            f'    <parent link="seg_{i}_mid"/>',
            f'    <child link="seg_{i}_link"/>',
            '    <origin xyz="0 0 0" rpy="0 0 0"/>',
            '    <axis xyz="1 0 0"/>',
            f'    <limit lower="{-JOINT_LIMIT}" upper="{JOINT_LIMIT}" effort="1.0" velocity="4.0"/>',
            '  </joint>',
            f'  <link name="seg_{i}_link">',
            '    <visual>',
            '      <origin xyz="0 0 0" rpy="0 0 0"/>',
            f'      <geometry><mesh filename="{PKG_URI}/vertebra_{i}.stl" scale="0.001 0.001 0.001"/></geometry>',
            f'      <material name="{mat}"/>',
            '    </visual>',
            '  </link>',
            '',
        ]
        parent_link = f"seg_{i}_link"

    # Articulated tip_cap seated on vertebra_14 ball
    tip_z = seg_ball_z_m(NUM_SEGMENTS - 1)
    lines += [
        '  <joint name="tip_pitch" type="revolute">',
        f'    <parent link="{parent_link}"/>',
        '    <child link="tip_mid"/>',
        f'    <origin xyz="0 0 {tip_z:.6f}" rpy="0 0 0"/>',
        '    <axis xyz="0 1 0"/>',
        f'    <limit lower="{-JOINT_LIMIT}" upper="{JOINT_LIMIT}" effort="1.0" velocity="4.0"/>',
        '  </joint>',
        '  <link name="tip_mid"/>',
        '  <joint name="tip_roll" type="revolute">',
        '    <parent link="tip_mid"/>',
        '    <child link="tip_cap_link"/>',
        '    <origin xyz="0 0 0" rpy="0 0 0"/>',
        '    <axis xyz="1 0 0"/>',
        f'    <limit lower="{-JOINT_LIMIT}" upper="{JOINT_LIMIT}" effort="1.0" velocity="4.0"/>',
        '  </joint>',
        '  <link name="tip_cap_link">',
        '    <visual>',
        '      <origin xyz="0 0 0" rpy="0 0 0"/>',
        f'      <geometry><mesh filename="{PKG_URI}/tip_cap.stl" scale="0.001 0.001 0.001"/></geometry>',
        '      <material name="tip_gold"/>',
        '    </visual>',
        '  </link>',
        '</robot>',
        '',
    ]
    return "\n".join(lines)


def build_servo_panel_urdf() -> str:
    lines = [
        '<?xml version="1.0"?>',
        '<robot name="mg90s_4servo_panel">',
        '  <link name="panel_base"/>',
    ]
    for sname in SERVO_NAMES:
        lines += [
            f'  <link name="{sname}_dummy"/>',
            f'  <joint name="{sname}" type="revolute">',
            '    <parent link="panel_base"/>',
            f'    <child link="{sname}_dummy"/>',
            '    <origin xyz="0 0 0" rpy="0 0 0"/>',
            '    <axis xyz="0 0 1"/>',
            '    <limit lower="-1.5708" upper="1.5708" effort="2.0" velocity="6.0"/>',
            '  </joint>',
        ]
    lines += ['</robot>', '']
    return "\n".join(lines)


def main():
    URDF_DIR.mkdir(parents=True, exist_ok=True)
    main_urdf = URDF_DIR / "octopus_arm.urdf"
    panel_urdf = URDF_DIR / "servo_panel.urdf"
    main_urdf.write_text(build_main_urdf(), encoding="utf-8")
    panel_urdf.write_text(build_servo_panel_urdf(), encoding="utf-8")
    print(f"[OK] Generated {main_urdf}")
    print(f"[OK] Generated {panel_urdf}")


if __name__ == "__main__":
    main()
