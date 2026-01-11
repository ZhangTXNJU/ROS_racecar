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
    racecar_control = get_package_share_directory('racecar_control')
    racecar_pkg = get_package_share_directory('racecar')

    world_name = LaunchConfiguration('world_name', default='racecar')
    x_pos = LaunchConfiguration('x_pos', default='-5.388334')
    y_pos = LaunchConfiguration('y_pos', default='-4.094883')
    z_pos = LaunchConfiguration('z_pos', default='0.05')

    # Process xacro to URDF
    xacro_file = os.path.join(racecar_description, 'urdf', 'racecar.xacro')
    robot_description = Command(['xacro ', xacro_file])

    # Set GAZEBO_MODEL_PATH - include the share directory (parent of racecar_description)
    # This allows Gazebo to resolve package:// URIs by looking for package_name as a model
    share_dir = os.path.dirname(racecar_description)  # This is the share directory
    racecar_gazebo_models = os.path.join(racecar_gazebo, 'model')
    
    # Build the complete model path
    gazebo_model_path_parts = [share_dir, racecar_gazebo_models]
    existing_path = os.environ.get('GAZEBO_MODEL_PATH', '')
    if existing_path:
        gazebo_model_path_parts.append(existing_path)
    gazebo_model_path = ':'.join(gazebo_model_path_parts)

    return LaunchDescription([
        # Set environment variables for Gazebo to find models
        SetEnvironmentVariable('GAZEBO_MODEL_PATH', gazebo_model_path),
        
        DeclareLaunchArgument('world_name', default_value='racecar'),
        DeclareLaunchArgument('x_pos', default_value='-5.388334'),
        DeclareLaunchArgument('y_pos', default_value='-4.094883'),
        DeclareLaunchArgument('z_pos', default_value='0.0'),

        # Gazebo (using standard gazebo_ros launch) - GUI disabled for headless/VM
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([os.path.join(
                get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')]),
            # pass gui=false to avoid launching gzclient (useful in VMs/headless)
            launch_arguments={'world': [racecar_gazebo, '/worlds/', world_name, '.world'], 'verbose': 'true', 'gui': 'false'}.items(),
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
            period=5.0,  # Wait 5 seconds for Gazebo to start
            actions=[
                Node(
                    package='gazebo_ros',
                    executable='spawn_entity.py',
                    name='spawn_entity',
                    output='screen',
                    arguments=['-entity', 'racecar', 
                               '-topic', 'robot_description',
                               '-x', x_pos, '-y', y_pos, '-z', z_pos,
                               '-timeout', '120']  # Increase timeout
                ),
            ]
        ),

        # NOTE: keyboard teleop is NOT auto-launched here. Run interactively in a terminal
        # Example (separate terminal):
        # python3 <workspace>/install/racecar_gazebo/lib/racecar_gazebo/keyboard_teleop.py

        # Ackermann to Twist Converter
        Node(
            package='racecar_gazebo',
            executable='ackermann_to_twist.py',
            name='ackermann_to_twist',
            output='screen'
        ),
        
        # Mux (dummy for now)
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([os.path.join(racecar_pkg, 'launch', 'mux.launch.py')])
        ),
        
        # TODO: Add Controllers Spawner here if racecar_control is migrated
    ])
