from launch import LaunchDescription
from launch.actions import ExecuteProcess, LogInfo, DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('drone_gazebo_launch_common', Path(__file__).with_name('common.py'))
_common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_common)


def generate_launch_description():
    return LaunchDescription(_common.simulation_actions() + [
        DeclareLaunchArgument('interactive', default_value='true',
                              description='Launch keyboard teleop (requires a terminal; otherwise run the documented fallback).'),
        LogInfo(msg='Keyboard teleop uses /X3/gazebo/command/twist. Stop it with Ctrl+C before starting autonomous control.'),
        ExecuteProcess(cmd=['gnome-terminal', '--wait', '--', 'ros2', 'run',
                            'teleop_twist_keyboard', 'teleop_twist_keyboard',
                            '--ros-args', '-r', 'cmd_vel:=/X3/gazebo/command/twist'],
                       output='screen', condition=IfCondition(LaunchConfiguration('interactive')))])
