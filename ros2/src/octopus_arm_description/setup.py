import os
from glob import glob
from setuptools import find_packages, setup

package_name = "octopus_arm_description"

setup(
    name=package_name,
    version="0.2.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.launch.py")),
        (os.path.join("share", package_name, "urdf"), glob("urdf/*.urdf")),
        (os.path.join("share", package_name, "rviz"), glob("rviz/*.rviz")),
        (os.path.join("share", package_name, "meshes"), glob("meshes/*.stl")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Saleh Houranfar",
    maintainer_email="saleh@tgrn.ir",
    description="4-Servo Quad-Arch Tendon-Driven Octopus Robotic Arm ROS 2 Description & Simulation",
    license="MIT",
    entry_points={
        "console_scripts": [
            "tendon_kinematics = octopus_arm_description.tendon_kinematics:main",
            "arduino_bridge = octopus_arm_description.arduino_servo_bridge:main",
        ],
    },
)
# ROS 2 package configuration (Linguist refresh)
