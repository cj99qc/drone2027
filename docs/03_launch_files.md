# 03 — Launch files

ROS 2 launch files assemble processes, arguments, conditions and events. They make a simulation reproducible and prevent long Gazebo command lines from becoming tribal knowledge.

`drone_gazebo/launch/simulation.launch.py` starts Gazebo Classic, robot_state_publisher and spawn_entity. `teleop.launch.py` adds keyboard control. `drone_hover/launch/autonomous.launch.py` composes simulation, PID, and optional RViz/PlotJuggler. The PID waits for valid advancing odometry, rather than assuming that Gazebo is ready after a fixed delay.

`use_sim_time` makes ROS nodes follow `/clock`; `world`, `gui`, `verbose` and target coordinates are launch arguments. If keyboard input has no controlling terminal, launch simulation separately and run `ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/X3/gazebo/command/twist` in a focused terminal. Stop teleop before autonomous control.

Removing launch composition makes configuration drift likely. Common mistakes are forgetting to forward arguments to included launches and mixing wall and simulation time. Experiment with `gui:=false` and compare `/clock` to wall time.
