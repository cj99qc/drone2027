from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    autonomous = PathJoinSubstitution([
        FindPackageShare('drone_hover'), 'launch', 'autonomous.launch.py'])
    detector = PathJoinSubstitution([
        FindPackageShare('drone_vision'), 'launch', 'qr_detection.launch.py'])
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('world', default_value=PathJoinSubstitution([
            FindPackageShare('drone_gazebo'), 'worlds', 'practice.world'])),
        DeclareLaunchArgument('verbose', default_value='false'),
        DeclareLaunchArgument('target_x', default_value='2.0'),
        DeclareLaunchArgument('target_y', default_value='2.0'),
        DeclareLaunchArgument('target_z', default_value='3.0'),
        DeclareLaunchArgument('target_payload', default_value=''),
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument('enable_rviz', default_value='false'),
        DeclareLaunchArgument('enable_plotjuggler', default_value='false'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(autonomous),
            launch_arguments={'gui': LaunchConfiguration('gui'),
                              'world': LaunchConfiguration('world'),
                              'verbose': LaunchConfiguration('verbose'),
                              'target_x': LaunchConfiguration('target_x'),
                              'target_y': LaunchConfiguration('target_y'),
                              'target_z': LaunchConfiguration('target_z'),
                              'use_sim_time': LaunchConfiguration('use_sim_time'),
                              'enable_rviz': LaunchConfiguration('enable_rviz'),
                              'enable_plotjuggler': LaunchConfiguration('enable_plotjuggler')}.items()),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(detector),
            launch_arguments={'target_payload': LaunchConfiguration('target_payload'),
                              'use_sim_time': LaunchConfiguration('use_sim_time')}.items()),
    ])
