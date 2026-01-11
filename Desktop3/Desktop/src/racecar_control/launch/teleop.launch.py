#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess


def generate_launch_description():
    # Get package path
    pkg_share_dir = get_package_share_directory('racecar_control')
    keyboard_teleop_script = os.path.join(pkg_share_dir, '..', '..', 'lib', 'racecar_control', 'keyboard_teleop.py')
    
    return LaunchDescription([
        # Keyboard Teleop using ExecuteProcess instead of Node
        ExecuteProcess(
            cmd=['python3', keyboard_teleop_script],
            name='keyboard_teleop',
            output='screen'
        ),
    ])
