from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    rgb_topic = LaunchConfiguration("rgb_topic")
    depth_topic = LaunchConfiguration("depth_topic")
    observation_topic = LaunchConfiguration("observation_topic")

    return LaunchDescription(
        [
            DeclareLaunchArgument("rgb_topic", default_value="/oak/rgb/image_raw"),
            DeclareLaunchArgument("depth_topic", default_value="/oak/stereo/depth"),
            DeclareLaunchArgument("observation_topic", default_value="/visao_pequi/observations"),
            Node(
                package="visao_pequi",
                executable="sensor_bridge",
                name="sensor_bridge",
                parameters=[
                    {
                        "rgb_topic": rgb_topic,
                        "depth_topic": depth_topic,
                    }
                ],
                output="screen",
            ),
            Node(
                package="visao_pequi",
                executable="safety_fsm",
                name="safety_fsm",
                parameters=[
                    {
                        "observation_topic": observation_topic,
                    }
                ],
                output="screen",
            ),
        ]
    )
