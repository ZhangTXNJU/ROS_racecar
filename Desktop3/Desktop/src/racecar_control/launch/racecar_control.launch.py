#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node


def generate_launch_description():
    racecar_control = get_package_share_directory('racecar_control')
    racecar_description = get_package_share_directory('racecar_description')
    
    # Process xacro to URDF
    xacro_file = os.path.join(racecar_description, 'urdf', 'racecar.xacro')
    robot_description = Command(['xacro ', xacro_file])

    return LaunchDescription([
        # Robot State Publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_description}]
        ),

        # Ackermann to Twist converter - publishes /cmd_vel for Gazebo diff_drive plugin
        Node(
            package='racecar_gazebo',
            executable='ackermann_to_twist.py',
            name='ackermann_to_twist',
            output='screen',
            remappings=[
                ('/vesc/ackermann_cmd_mux/input/teleop', '/vesc/ackermann_cmd_mux/input/teleop'),
            ]
        ),

        # Gazebo odometry node
        Node(
            package='racecar_gazebo',
            executable='gazebo_odometry.py',
            name='gazebo_odometry_node',
            output='screen'
        ),
    ])
