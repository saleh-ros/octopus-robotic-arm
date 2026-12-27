# Octopus Robotic Arm

A 15-segment, support-free FDM continuum robotic arm featuring a parametric OpenSCAD mechanical design, ROS 2 URDF description, 8-servo antagonistic tendon kinematics, and real-time RViz2 visualization.

> **Status:** Active Development (Work in Progress) -- 3D-printable continuum hardware and ROS 2 8-servo RViz2 simulation are complete. Motorized base fabrication and microcontroller firmware integration are currently in progress.

---

## Simulation & Hardware Preview

| ROS 2 / RViz2 8-Servo Tendon Simulation | 3D-Printed 15-Segment Prototype |
| :---: | :---: |
| ![RViz2 8-Servo Simulation](docs/media/rviz_demo.gif) | ![Printed Prototype](docs/images/prototype.jpeg) |

[Watch / Download Full-Resolution Simulation Video (MP4)](docs/media/rviz_demo.mp4)

---

## System Architecture

The continuum arm uses 15 tapered ball-and-socket vertebrae divided into two independently actuated sections driven by **8 base-mounted servos**:

| Parameter | Specification |
| :--- | :--- |
| Total Segments | 15 tapered ball-and-socket vertebrae |
| Arm Length | ~270 mm (18 mm per segment) |
| Taper Profile | 33 mm base diameter to 19 mm tip diameter |
| Lower Section (Segments 1-5) | 4 antagonistic servos (`servo_1_lower_px` to `servo_4_lower_ny`) |
| Upper Section (Segments 6-15) | 4 antagonistic servos (`servo_5_upper_px` to `servo_8_upper_ny`) |
| Per-Segment Range | +/-0.35 rad (~+/-20 deg) on both Pitch and Roll axes |
| Fabrication | Support-free FDM 3D printing (45 deg socket geometry) |

### ROS 2 Control Pipeline

```text
[joint_state_publisher_gui (8 Servo Sliders)]
                     |
              /servo_commands
                     v
            [tendon_kinematics]
      (Constant-Curvature Tendon Mapping)
                     |
               /joint_states
                     v
         [robot_state_publisher] ---> [RViz2 Visualization]
```

* **Lower 4 Servos (Cyan Horns):** Bend segments 1-5 across +/-X and +/-Y axes.
* **Upper 4 Servos (Amber Horns):** Independently bend segments 6-15 for compound curves and S-shapes.
* The `/servo_commands` topic is structured to bridge directly to an embedded microcontroller (ESP32 / Arduino) for synchronized sim-to-real actuation.

---

## Repository Structure

```text
octopus-robotic-arm/
├── cad/
│   └── arm.scad                        # Parametric OpenSCAD model
├── docs/
│   ├── images/
│   │   └── prototype.jpeg              # Printed continuum prototype
│   └── media/
│       ├── rviz_demo.gif               # Inline RViz2 simulation preview
│       └── rviz_demo.mp4               # Full-resolution RViz2 recording
├── ros2/
│   └── src/
│       └── octopus_arm_description/
│           ├── launch/
│           │   └── display_servos.launch.py
│           ├── octopus_arm_description/
│           │   └── tendon_kinematics.py
│           ├── rviz/
│           │   └── octopus_arm.rviz
│           ├── scripts/
│           │   └── generate_urdf.py    # Procedural URDF generator
│           ├── urdf/
│           │   ├── octopus_arm.urdf
│           │   └── servo_panel.urdf
│           ├── package.xml
│           └── setup.py
├── stl/
│   └── octopus_arm_plate.stl           # Print-ready full build plate
├── LICENSE
└── README.md
```

---

## Running the ROS 2 Simulation

Tested on **Ubuntu 24.04 LTS** with **ROS 2 Jazzy**.

### 1. Install Dependencies

```bash
sudo apt update
sudo apt install -y \
  ros-jazzy-robot-state-publisher \
  ros-jazzy-joint-state-publisher-gui \
  ros-jazzy-rviz2 \
  python3-colcon-common-extensions
```

### 2. Clone and Build

```bash
git clone https://github.com/saleh-ros/octopus-robotic-arm.git
cd octopus-robotic-arm/ros2
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
```

### 3. Launch RViz2 (8-Servo Tendon Control)

```bash
source install/setup.bash
ros2 launch octopus_arm_description display_servos.launch.py
```

Use the 8 sliders in the GUI window (`servo_1_lower_px` through `servo_8_upper_ny`) to actuate the lower and upper continuum sections and observe synchronized servo horn rotation on the base.

### Regenerating the URDF (Optional)

If you modify geometric parameters (segment count, length, taper, or joint limits) inside `scripts/generate_urdf.py`, regenerate the URDF files and rebuild:

```bash
python3 src/octopus_arm_description/scripts/generate_urdf.py
colcon build --symlink-install
```

---

## Roadmap

- [x] Parametric 15-segment support-free OpenSCAD design & printable STL plate
- [x] Procedural ROS 2 URDF with 15 gimbal segments and 8 base-mounted servos
- [x] 8-servo antagonistic tendon kinematics node and RViz2 simulation
- [ ] Motorized 8-servo base enclosure CAD & 3D print
- [ ] Microcontroller firmware (ESP32 / micro-ROS or Serial bridge) subscribed to `/servo_commands`
- [ ] Inverse kinematics solver for 3D tip trajectory tracking

---

## License

This project is licensed under the terms of the [LICENSE](LICENSE) file.
