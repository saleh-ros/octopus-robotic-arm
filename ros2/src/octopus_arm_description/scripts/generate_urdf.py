#!/usr/bin/env python3
import math
import os

NUM_LOWER = 5
NUM_UPPER = 10
TOTAL_SEGMENTS = NUM_LOWER + NUM_UPPER  # 15
SEG_HEIGHT = 0.018       # 18 mm -> 15 * 18 = 270 mm
BASE_RADIUS = 0.068      # 136 mm base housing for 8 servos
BASE_HEIGHT = 0.060      # 60 mm base height
R_START = 0.0165         # 33 mm bottom vertebra diameter
R_END = 0.0095           # 19 mm top vertebra diameter
SEG_LIMIT = 0.35         # ~20 deg per joint (pitch & roll)
SERVO_LIMIT = 1.5708     # +/-90 deg servo horn travel

SERVOS = [
    # (name, angle_deg, section)
    ('servo_1_lower_px',   0, 'lower'),
    ('servo_2_lower_nx', 180, 'lower'),
    ('servo_3_lower_py',  90, 'lower'),
    ('servo_4_lower_ny', 270, 'lower'),
    ('servo_5_upper_px',  45, 'upper'),
    ('servo_6_upper_nx', 225, 'upper'),
    ('servo_7_upper_py', 135, 'upper'),
    ('servo_8_upper_ny', 315, 'upper'),
]


def build_arm_urdf() -> str:
    lines = [
        '<?xml version="1.0"?>',
        '<robot name="octopus_robotic_arm">',
        '',
        '  <material name="matte_black"><color rgba="0.10 0.10 0.10 1.0"/></material>',
        '  <material name="dark_metal"><color rgba="0.24 0.24 0.26 1.0"/></material>',
        '  <material name="lower_white"><color rgba="0.90 0.90 0.92 1.0"/></material>',
        '  <material name="upper_titanium"><color rgba="0.58 0.60 0.64 1.0"/></material>',
        '  <material name="joint_ball"><color rgba="0.32 0.32 0.35 1.0"/></material>',
        '  <material name="accent_cyan"><color rgba="0.15 0.75 0.90 1.0"/></material>',
        '  <material name="accent_amber"><color rgba="0.95 0.65 0.15 1.0"/></material>',
        '',
        '  <!-- Base housing containing 8 servos -->',
        '  <link name="base_link">',
        '    <visual>',
        f'      <origin xyz="0 0 {BASE_HEIGHT / 2:.4f}" rpy="0 0 0"/>',
        f'      <geometry><cylinder radius="{BASE_RADIUS:.4f}" length="{BASE_HEIGHT:.4f}"/></geometry>',
        '      <material name="matte_black"/>',
        '    </visual>',
        '    <collision>',
        f'      <origin xyz="0 0 {BASE_HEIGHT / 2:.4f}" rpy="0 0 0"/>',
        f'      <geometry><cylinder radius="{BASE_RADIUS:.4f}" length="{BASE_HEIGHT:.4f}"/></geometry>',
        '    </collision>',
        '    <inertial>',
        '      <mass value="0.6"/>',
        '      <inertia ixx="0.001" ixy="0" ixz="0" iyy="0.001" iyz="0" izz="0.0015"/>',
        '    </inertial>',
        '  </link>',
        '',
    ]

    # Add 8 servos + rotating pulleys on the base
    servo_ring_r = 0.052
    for name, deg, section in SERVOS:
        rad = math.radians(deg)
        sx = servo_ring_r * math.cos(rad)
        sy = servo_ring_r * math.sin(rad)
        mat = 'accent_cyan' if section == 'lower' else 'accent_amber'

        lines += [
            f'  <link name="{name}_body">',
            '    <visual>',
            '      <origin xyz="0 0 0" rpy="0 0 0"/>',
            '      <geometry><box size="0.016 0.012 0.022"/></geometry>',
            '      <material name="dark_metal"/>',
            '    </visual>',
            '  </link>',
            f'  <joint name="{name}_mount" type="fixed">',
            '    <parent link="base_link"/>',
            f'    <child link="{name}_body"/>',
            f'    <origin xyz="{sx:.4f} {sy:.4f} {BASE_HEIGHT - 0.011:.4f}" rpy="0 0 {rad:.4f}"/>',
            '  </joint>',
            f'  <link name="{name}_horn">',
            '    <visual>',
            '      <origin xyz="0 0 0" rpy="0 0 0"/>',
            '      <geometry><cylinder radius="0.0065" length="0.004"/></geometry>',
            f'      <material name="{mat}"/>',
            '    </visual>',
            '    <visual>',
            '      <origin xyz="0.007 0 0.001" rpy="0 0 0"/>',
            '      <geometry><box size="0.014 0.0035 0.003"/></geometry>',
            f'      <material name="{mat}"/>',
            '    </visual>',
            '  </link>',
            f'  <joint name="{name}" type="revolute">',
            f'    <parent link="{name}_body"/>',
            f'    <child link="{name}_horn"/>',
            '    <origin xyz="0 0 0.0135" rpy="0 0 0"/>',
            '    <axis xyz="0 0 1"/>',
            f'    <limit lower="-{SERVO_LIMIT}" upper="{SERVO_LIMIT}" effort="2.0" velocity="4.0"/>',
            '  </joint>',
            '',
        ]

    # Add 15 tapered ball-and-socket segments
    parent = 'base_link'
    z_offset = BASE_HEIGHT + 0.004

    for i in range(1, TOTAL_SEGMENTS + 1):
        t = (i - 1) / (TOTAL_SEGMENTS - 1)
        r = R_START + t * (R_END - R_START)
        ball_r = r * 0.52
        body_mat = 'lower_white' if i <= NUM_LOWER else 'upper_titanium'
        stripe_mat = 'accent_cyan' if i <= NUM_LOWER else 'accent_amber'
        idx = f'{i:02d}'

        gimbal_link = f'seg_{idx}_gimbal'
        seg_link = f'seg_{idx}_link'

        lines += [
            f'  <!-- Segment {idx} ({("Lower" if i <= NUM_LOWER else "Upper")} Section) -->',
            f'  <link name="{gimbal_link}">',
            '    <inertial>',
            '      <mass value="0.001"/>',
            '      <inertia ixx="1e-6" ixy="0" ixz="0" iyy="1e-6" iyz="0" izz="1e-6"/>',
            '    </inertial>',
            '  </link>',
            f'  <joint name="seg_{idx}_pitch" type="revolute">',
            f'    <parent link="{parent}"/>',
            f'    <child link="{gimbal_link}"/>',
            f'    <origin xyz="0 0 {z_offset:.4f}" rpy="0 0 0"/>',
            '    <axis xyz="0 1 0"/>',
            f'    <limit lower="-{SEG_LIMIT}" upper="{SEG_LIMIT}" effort="1.0" velocity="3.0"/>',
            '  </joint>',
            f'  <joint name="seg_{idx}_roll" type="revolute">',
            f'    <parent link="{gimbal_link}"/>',
            f'    <child link="{seg_link}"/>',
            '    <origin xyz="0 0 0" rpy="0 0 0"/>',
            '    <axis xyz="1 0 0"/>',
            f'    <limit lower="-{SEG_LIMIT}" upper="{SEG_LIMIT}" effort="1.0" velocity="3.0"/>',
            '  </joint>',
            f'  <link name="{seg_link}">',
            '    <visual>',
            '      <origin xyz="0 0 0" rpy="0 0 0"/>',
            f'      <geometry><sphere radius="{ball_r:.4f}"/></geometry>',
            '      <material name="joint_ball"/>',
            '    </visual>',
            '    <visual>',
            f'      <origin xyz="0 0 {SEG_HEIGHT * 0.50:.4f}" rpy="0 0 0"/>',
            f'      <geometry><cylinder radius="{r:.4f}" length="{SEG_HEIGHT * 0.62:.4f}"/></geometry>',
            f'      <material name="{body_mat}"/>',
            '    </visual>',
            '    <visual>',
            f'      <origin xyz="{r:.4f} 0 {SEG_HEIGHT * 0.50:.4f}" rpy="0 0 0"/>',
            '      <geometry><box size="0.0025 0.0035 0.005"/></geometry>',
            f'      <material name="{stripe_mat}"/>',
            '    </visual>',
            '    <collision>',
            f'      <origin xyz="0 0 {SEG_HEIGHT * 0.50:.4f}" rpy="0 0 0"/>',
            f'      <geometry><cylinder radius="{r:.4f}" length="{SEG_HEIGHT * 0.70:.4f}"/></geometry>',
            '    </collision>',
            '    <inertial>',
            '      <mass value="0.015"/>',
            '      <inertia ixx="1e-5" ixy="0" ixz="0" iyy="1e-5" iyz="0" izz="1e-5"/>',
            '    </inertial>',
            '  </link>',
            '',
        ]

        parent = seg_link
        z_offset = SEG_HEIGHT

    # End-effector tip frame
    lines += [
        '  <link name="tip_link">',
        '    <visual>',
        '      <origin xyz="0 0 0" rpy="0 0 0"/>',
        f'      <geometry><sphere radius="{R_END * 0.75:.4f}"/></geometry>',
        '      <material name="accent_amber"/>',
        '    </visual>',
        '  </link>',
        '  <joint name="tip_fixed_joint" type="fixed">',
        f'    <parent link="{parent}"/>',
        '    <child link="tip_link"/>',
        f'    <origin xyz="0 0 {SEG_HEIGHT:.4f}" rpy="0 0 0"/>',
        '  </joint>',
        '</robot>',
    ]
    return '\n'.join(lines) + '\n'


def build_servo_panel_urdf() -> str:
    lines = [
        '<?xml version="1.0"?>',
        '<robot name="octopus_servo_panel">',
        '  <link name="panel_base"/>',
    ]
    for name, _, _ in SERVOS:
        lines += [
            f'  <link name="{name}_dummy"/>',
            f'  <joint name="{name}" type="revolute">',
            '    <parent link="panel_base"/>',
            f'    <child link="{name}_dummy"/>',
            '    <axis xyz="0 0 1"/>',
            f'    <limit lower="-{SERVO_LIMIT}" upper="{SERVO_LIMIT}" effort="1.0" velocity="3.0"/>',
            '  </joint>',
        ]
    lines.append('</robot>')
    return '\n'.join(lines) + '\n'


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    urdf_dir = os.path.abspath(os.path.join(script_dir, '..', 'urdf'))
    os.makedirs(urdf_dir, exist_ok=True)

    arm_path = os.path.join(urdf_dir, 'octopus_arm.urdf')
    panel_path = os.path.join(urdf_dir, 'servo_panel.urdf')

    with open(arm_path, 'w') as f:
        f.write(build_arm_urdf())
    with open(panel_path, 'w') as f:
        f.write(build_servo_panel_urdf())

    print(f'[OK] Generated: {arm_path}')
    print(f'[OK] Generated: {panel_path}')


if __name__ == '__main__':
    main()
