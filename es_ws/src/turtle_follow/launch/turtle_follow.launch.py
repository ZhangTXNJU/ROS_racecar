from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([

        # 启动 turtlesim
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            name='sim'
        ),

        # 生成第二只乌龟
        Node(
            package='turtle_follow',
            executable='tf_spawn',
            name='spawn_turtle2'
        ),

        # 发布 TF 坐标
        Node(
            package='turtle_follow',
            executable='tf_broadcaster',
            name='broadcaster'
        ),

        # 监听 TF 并控制 turtle2
        Node(
            package='turtle_follow',
            executable='tf_listener',
            name='listener'
        ),
    ])
