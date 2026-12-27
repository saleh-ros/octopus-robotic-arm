# Octopus Robotic Arm

> **Status: Work in Progress (WIP)**
> This project is actively under development. The 3D-printable mechanical arm is the first milestone; motorized tendon actuation, drive base, firmware, and control integration are planned for upcoming updates.

A parametric, 3D-printable **15-segment tendon-driven continuum robotic arm** inspired by an octopus tentacle, designed in OpenSCAD for **support-free FDM printing**.

<p align="center"><img src="docs/images/prototype.jpeg" alt="3D Printed Prototype" width="420" /></p>

## Features

- **15 Tapered Vertebrae:** Smoothly tapers from a 33 mm base diameter (`base_radius = 16.5 mm`) to a 19 mm tip diameter (`tip_radius = 9.5 mm`).
- **Support-Free Ball-and-Socket Joints:** Self-supporting 45-degree internal socket geometry with `0.25 mm` radial clearance for smooth multi-axis bending without print supports.
- **Anti-Twist Central Spine Bore:** Rounded-square central channel (`spine_r = 1.6 mm`) with flared entries to prevent axial twisting while routing a flexible spine or internal wiring.
- **4-Tendon Hourglass Channels:** Four tendon paths at 90-degree intervals (`1.7 mm` bore diameter, `2.4 mm` edge margin) with flared entries and exits to reduce cable friction and wear.
- **Integrated Base Mount & Tip Cap:**
  - Base flange with 4x M3 mounting holes and `4.3 mm` sockets for 4 mm OD Bowden PTFE guide tubes.
  - Tip cap with recessed tendon knot pockets and a center mounting socket.

## Repository Structure

    octopus-robotic-arm/
    ├── cad/
    │   └── arm.scad                 # Parametric OpenSCAD source
    ├── stl/
    │   └── octopus_arm_plate.stl    # Ready-to-print plate (15 vertebrae + base + tip)
    ├── docs/
    │   └── images/
    │       └── prototype.jpeg        # 3D-printed prototype photo
    ├── LICENSE
    └── README.md

## 3D Printing Recommendations

- **Material:** PLA or PETG
- **Nozzle:** 0.4 mm
- **Layer Height:** 0.16 mm - 0.20 mm
- **Supports:** None required
- **Walls / Infill:** 3+ perimeters, 20-30% infill

## Customizing & Rendering

Open `cad/arm.scad` in OpenSCAD to adjust segment count, taper radii, joint clearance, or tendon bore sizes. To export the print plate from the terminal:

    openscad -o stl/octopus_arm_plate.stl cad/arm.scad

## Roadmap

- [x] Parametric 15-segment OpenSCAD design
- [x] Support-free 3D-printed mechanical prototype
- [ ] Motorized tendon-drive base (servos / winches + PTFE routing)
- [ ] Embedded controller firmware (ESP32 / microcontroller)
- [ ] Kinematics model and closed-loop / ROS 2 control integration

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
