import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('octopus_arm_description')
    arm_urdf_path = os.path.join(pkg_share, 'urdf', 'octopus_arm.urdf')
    servo_panel_urdf_path = os.path.join(pkg_share, 'urdf', 'servo_panel.urdf')
    rviz_config_path = os.path.join(pkg_share, 'rviz', 'octopus_arm.rviz')

    with open(arm_urdf_path, 'r') as f:
        robot_description = f.read()

    return LaunchDescription([
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_description}],
        ),
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            name='servo_control_panel',
            output='screen',
            arguments=[servo_panel_urdf_path],
            remappings=[
                ('joint_states', 'servo_commands'),
                ('robot_description', 'servo_panel_description'),
            ],
        ),
        Node(
            package='octopus_arm_description',
            executable='tendon_kinematics',
            name='tendon_kinematics',
            output='screen',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', rviz_config_path],
        ),
    ])
