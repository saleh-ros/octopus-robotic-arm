# Octopus Robotic Arm

A 3D-printable, support-free **15-segment tendon-driven continuum robotic arm** paired with an ultra-light **4x MG90S quad-arch servo base**, a **ROS 2 Jazzy + RViz2** digital twin using exact CAD STL meshes, and a real-time **Arduino UNO R4 Minima** serial controller.

---

## Live Demo & 3D-Printed Prototype

| 3D-Printed Physical Prototype | ROS 2 / RViz2 Live Simulation & Control |
| :---: | :---: |
| ![Printed Prototype](docs/media/printed_prototype.gif) | ![RViz2 Live Demo](docs/media/rviz_live_demo.gif) |

---

## Key Features

- **15-Segment Ball-and-Socket Continuum Arm (cad/arm.scad):**
  - Tapered vertebrae (33 mm base to 19 mm tip) with self-supporting 45-deg ball-and-socket joints, anti-twist central spine bore, hourglass tendon channels, and base_mount (51 mm bolt-on flange with r = 14.1 mm PTFE sockets).
- **Ultra-Light 4x MG90S Quad-Arch Servo Base (cad/servo_base_4x_mg90.scad):**
  - 100% support-free FDM design tuned for a 0.4 mm nozzle (~35-44 g total filament).
  - Vertical-winch pulley orientation (40.4 mm spoked pulleys, 36.6 mm V-groove, 57.5 mm linear pull over 180 deg) aligned directly tangent beneath the r = 14.1 mm tendon ports.
  - Exact flush outer-face tapered pockets for uncut 32.5 mm stock MG90S double-arm horns.
- **ROS 2 Jazzy Digital Twin (ros2/src/octopus_arm_description):**
  - Procedurally generated URDF referencing **22 exact STL meshes** exported directly from OpenSCAD.
  - Real-time 4-tendon continuum kinematics node (tendon_kinematics) with live red tendon MarkerArray visualization in RViz2.
- **Real-Time Hardware Synchronization (firmware/ + arduino_bridge):**
  - Simultaneous control of the RViz2 digital twin and physical MG90S servos via **Arduino UNO R4 Minima** over 115200 baud USB serial.

---

## Wiring & Pinout (Arduino UNO R4 Minima)

| ROS 2 Joint Name | Arm Axis | Arduino UNO R4 Minima Pin |
| :--- | :---: | :---: |
| servo_0_xp | +X Tendon | **D9** |
| servo_1_yp | +Y Tendon | **D6** |
| servo_2_xm | -X Tendon | **D5** |
| servo_3_ym | -Y Tendon | **D3** |

> **Power Note:** Power the four MG90S servos from a dedicated **5V (>= 2A)** external power supply and connect **GND** in common with the Arduino UNO R4 Minima. Do not power the servos directly from the Arduino 5V pin.

---

## 3D Printing & Fabrication

Ready-to-slice support-free STL plates (tuned for 0.4 mm nozzle, 0.2 mm layer height, 3 walls, 15% Gyroid infill):

- stl/octopus_arm_plate.stl — Full 15-segment arm (base_mount, 15 vertebrae, tip_cap)
- stl/servo_base_4x_mg90_nozzle04.stl — Complete 4-servo base (servo_ring, upside-down arch_crown, 4x spoked pulleys)
- stl/fit_test_1servo_1pulley_nozzle04.stl — Quick ~6 g fit-test (1 pulley + 1 MG90S pylon)

---

## Repository Structure

```text
octopus-robotic-arm/
├── cad/
│   ├── arm.scad                        # 15-segment parametric continuum arm
│   └── servo_base_4x_mg90.scad         # Ultra-light quad-arch 4x MG90S servo base
├── stl/
│   ├── octopus_arm_plate.stl
│   ├── servo_base_4x_mg90_nozzle04.stl
│   └── fit_test_1servo_1pulley_nozzle04.stl
├── firmware/
│   └── octopus_arm_r4_minima/
│       └── octopus_arm_r4_minima.ino   # 4-servo 115200-baud serial firmware (pins 9, 6, 5, 3)
├── ros2/src/octopus_arm_description/
│   ├── launch/display_servos.launch.py # Launches RViz2 + Slider GUI + Kinematics + Arduino Bridge
│   ├── meshes/                         # 22 exact STL meshes exported from OpenSCAD
│   ├── octopus_arm_description/
│   │   ├── tendon_kinematics.py        # 4-tendon continuum kinematics & tendon markers
│   │   └── arduino_servo_bridge.py     # Live ROS 2 -> Arduino R4 Minima serial bridge
│   ├── rviz/octopus_arm.rviz
│   ├── scripts/generate_urdf.py        # Procedural URDF generator
│   └── urdf/
└── docs/media/
    ├── printed_prototype.gif
    └── rviz_live_demo.gif
```

---

## Quick Start (ROS 2 Jazzy + Arduino UNO R4 Minima)

1. **Upload Firmware:** Open firmware/octopus_arm_r4_minima/octopus_arm_r4_minima.ino in Arduino IDE, select **Arduino UNO R4 Minima**, upload, and close the Serial Monitor.
2. **Install Serial Dependency (once):**
```bash
sudo apt install -y python3-serial
```
3. **Build & Launch Simultaneous Simulation + Hardware Control:**
```bash
cd ros2
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
ros2 launch octopus_arm_description display_servos.launch.py
```

---

## License

Distributed under the MIT License. See LICENSE for details.
