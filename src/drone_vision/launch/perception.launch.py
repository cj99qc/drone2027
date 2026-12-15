from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    simulation = PathJoinSubstitution([
        FindPackageShare('drone_gazebo'), 'launch', 'simulation.launch.py'])
    detector = PathJoinSubstitution([
        FindPackageShare('drone_vision'), 'launch', 'qr_detection.launch.py'])
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('world', default_value=PathJoinSubstitution([
            FindPackageShare('drone_gazebo'), 'worlds', 'practice.world'])),
        DeclareLaunchArgument('verbose', default_value='false'),
        DeclareLaunchArgument('target_payload', default_value=''),
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(simulation),
            launch_arguments={'gui': LaunchConfiguration('gui'),
                              'world': LaunchConfiguration('world'),
                              'verbose': LaunchConfiguration('verbose')}.items()),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(detector),
            launch_arguments={'target_payload': LaunchConfiguration('target_payload'),
                              'use_sim_time': LaunchConfiguration('use_sim_time')}.items()),
    ])
