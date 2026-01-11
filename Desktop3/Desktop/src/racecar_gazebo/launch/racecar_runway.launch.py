#!/usr/bin/env python3
"""
Launch file for line following demo with racecar in Gazebo.
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, IncludeLaunchDescription, DeclareLaunchArgument, SetEnvironmentVariable, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node


def generate_launch_description():
    racecar_gazebo = get_package_share_directory('racecar_gazebo')
    racecar_description = get_package_share_directory('racecar_description')

    world_name = LaunchConfiguration('world_name', default='racecar_runway')
    x_pos = LaunchConfiguration('x_pos', default='-5.388334')
    y_pos = LaunchConfiguration('y_pos', default='-4.094883')
    z_pos = LaunchConfiguration('z_pos', default='0.0')

    # Process xacro to URDF
    xacro_file = os.path.join(racecar_description, 'urdf', 'racecar.xacro')
    robot_description = Command(['xacro ', xacro_file])

    # Set GAZEBO_MODEL_PATH - include the share directory (parent of racecar_description)
    share_dir = os.path.dirname(racecar_description)
    racecar_gazebo_models = os.path.join(racecar_gazebo, 'model')
    
    gazebo_model_path_parts = [share_dir, racecar_gazebo_models]
    existing_path = os.environ.get('GAZEBO_MODEL_PATH', '')
    if existing_path:
        gazebo_model_path_parts.append(existing_path)
    gazebo_model_path = ':'.join(gazebo_model_path_parts)

    return LaunchDescription([
        # Set environment variables for Gazebo to find models
        SetEnvironmentVariable('GAZEBO_MODEL_PATH', gazebo_model_path),
        
        DeclareLaunchArgument('world_name', default_value='racecar_runway'),
        DeclareLaunchArgument('x_pos', default_value='-5.388334'),
        DeclareLaunchArgument('y_pos', default_value='-4.094883'),
        DeclareLaunchArgument('z_pos', default_value='0.0'),

        # Gazebo (using standard gazebo_ros launch)
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([os.path.join(
                get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')]),
            launch_arguments={
                'world': [racecar_gazebo, '/worlds/', world_name, '.world'],
                'verbose': 'true'
            }.items(),
        ),

        # Publish Robot State
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_description}]
        ),

        # Spawn Robot - delayed to allow Gazebo to fully start
        TimerAction(
            period=5.0,
            actions=[
                Node(
                    package='gazebo_ros',
                    executable='spawn_entity.py',
                    name='spawn_entity',
                    output='screen',
                    arguments=['-entity', 'racecar',
                               '-topic', 'robot_description',
                               '-x', x_pos, '-y', y_pos, '-z', z_pos,
                               '-timeout', '120']
                ),
            ]
        ),

        # Ackermann to Twist Converter
        Node(
            package='racecar_gazebo',
            executable='ackermann_to_twist.py',
            name='ackermann_to_twist',
            output='screen'
        ),

        # Gazebo Odometry - delayed
        TimerAction(
            period=8.0,
            actions=[
                Node(
                    package='racecar_gazebo',
                    executable='gazebo_odometry.py',
                    name='gazebo_odometry_node',
                    output='screen'
                ),
            ]
        ),

        # Line Follower - delayed
        TimerAction(
            period=10.0,
            actions=[
                Node(
                    package='racecar_gazebo',
                    executable='findLine.py',
                    name='follower',
                    output='screen'
                ),
            ]
        ),
    ])
