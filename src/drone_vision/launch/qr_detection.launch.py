from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('image_topic', default_value='/X3/camera/image_raw'),
        DeclareLaunchArgument('target_payload', default_value=''),
        DeclareLaunchArgument('publish_annotated_image', default_value='true'),
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        Node(package='drone_vision', executable='qr_detector', output='screen',
             parameters=[{
                 'image_topic': LaunchConfiguration('image_topic'),
                 'target_payload': LaunchConfiguration('target_payload'),
                 'publish_annotated_image': ParameterValue(
                     LaunchConfiguration('publish_annotated_image'), value_type=bool),
                 'use_sim_time': LaunchConfiguration('use_sim_time'),
             }]),
    ])
