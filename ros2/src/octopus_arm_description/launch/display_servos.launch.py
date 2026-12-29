import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory("octopus_arm_description")
    urdf_file = os.path.join(pkg_share, "urdf", "octopus_arm.urdf")
    panel_file = os.path.join(pkg_share, "urdf", "servo_panel.urdf")
    rviz_file = os.path.join(pkg_share, "rviz", "octopus_arm.rviz")

    with open(urdf_file, "r", encoding="utf-8") as f:
        robot_desc = f.read()

    port_arg = DeclareLaunchArgument(
        "port",
        default_value="",
        description="Serial port for Arduino UNO R4 Minima (empty = auto-detect)",
    )

    return LaunchDescription([
        port_arg,
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            name="robot_state_publisher",
            output="screen",
            parameters=[{"robot_description": robot_desc}],
        ),
        Node(
            package="joint_state_publisher_gui",
            executable="joint_state_publisher_gui",
            name="servo_control_gui",
            arguments=[panel_file],
            remappings=[("/joint_states", "/servo_states")],
            output="screen",
        ),
        Node(
            package="octopus_arm_description",
            executable="tendon_kinematics",
            name="tendon_kinematics",
            output="screen",
        ),
        Node(
            package="octopus_arm_description",
            executable="arduino_bridge",
            name="arduino_servo_bridge",
            parameters=[{"port": LaunchConfiguration("port")}],
            output="screen",
        ),
        Node(
            package="rviz2",
            executable="rviz2",
            name="rviz2",
            arguments=["-d", rviz_file],
            output="screen",
        ),
    ])
