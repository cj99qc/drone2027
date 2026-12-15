# ROS 2 Humble quadcopter hover lab

This project targets Ubuntu 22.04, ROS 2 Humble, and Gazebo Classic 11. The workspace directory is `drone` (this checkout). It runs a physics-backed Gazebo rigid body under a closed-loop ROS PID controller, with a forward camera and QR feedback for perception experiments.

## Physics model boundary

The quadcopter has a 1 kg body, inertia, collision geometry, and fixed arm/rotor visuals. `drone_gazebo` applies an idealized velocity response and gravity compensation with simple attitude damping. The rotor visuals do not generate thrust; there is no motor model, rotor mixing, aerodynamic model, or realistic aircraft envelope. This project is useful for ROS topics, frames, odometry and PID practice; it is not evidence of realistic rotorcraft performance.

## Build

Open a terminal in the workspace:

```bash
cd ~/drone
source /opt/ros/humble/setup.bash
MAKEFLAGS=-j1 CMAKE_BUILD_PARALLEL_LEVEL=1 colcon build --symlink-install --executor sequential
source install/setup.bash
```

Required system packages (install only if missing):

```bash
sudo apt install ros-humble-gazebo-ros-pkgs ros-humble-gazebo-dev libgazebo11-dev \
  ros-humble-xacro ros-humble-robot-state-publisher ros-humble-teleop-twist-keyboard \
  ros-humble-plotjuggler-ros ros-humble-gazebo-plugins ros-humble-cv-bridge \
  ros-humble-vision-msgs python3-opencv python3-colcon-common-extensions python3-matplotlib
```

## Launch

Start simulation only; autonomous control remains disabled:

```bash
source /opt/ros/humble/setup.bash
source ~/drone/install/setup.bash
ros2 launch drone_gazebo simulation.launch.py
```

Run headless with `gui:=false`, choose a world with `world:=/absolute/path/to/file.world`, or increase logs with `verbose:=true`.

Start simulation with keyboard teleoperation:

```bash
ros2 launch drone_gazebo teleop.launch.py
```

If the launcher has no interactive terminal, use two terminals. Terminal 1 runs `ros2 launch drone_gazebo simulation.launch.py`. Terminal 2 runs `ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/X3/gazebo/command/twist`. Stop teleop with Ctrl+C before starting autonomous control.

Start autonomous relative-position control (default offset 2, 2, 3 m from initial pose):

```bash
ros2 launch drone_hover autonomous.launch.py
```

Optional arguments:

```bash
ros2 launch drone_hover autonomous.launch.py gui:=false enable_rviz:=true enable_plotjuggler:=true target_x:=1.0 target_y:=1.0 target_z:=2.0 verbose:=true
```

Start the camera and QR feedback demonstration:

```bash
ros2 launch drone_vision perception.launch.py gui:=true
```

Run perception with autonomous position control:

```bash
ros2 launch drone_vision autonomous_perception.launch.py gui:=true target_payload:=X3-TARGET-001
```

Inspect decoded QR feedback:

```bash
ros2 topic echo /X3/qr/observation
ros2 topic echo /X3/qr/data
ros2 topic hz /X3/camera/image_raw
ros2 run rqt_image_view rqt_image_view /X3/qr/image_annotated
```

See [docs/15_camera_qr_and_rl_observations.md](docs/15_camera_qr_and_rl_observations.md) for topic schemas, image-coordinate conventions, and RL data guidance.

The controller waits for valid, advancing odometry and captures that position as the origin. Do not start teleop simultaneously. It detects an additional publisher on the command topic, sends zero and reports a conflict. It keeps holding after reporting the 10-second all-axis tolerance pass.

## Inspect topics and readiness

```bash
ros2 topic list -t
ros2 topic info -v /X3/gazebo/command/twist
ros2 topic echo /model/x3/odometry --once
ros2 topic echo /hover/status
```

Main interface topics are `/X3/gazebo/command/twist` (`geometry_msgs/Twist`), `/model/x3/odometry` (`nav_msgs/Odometry`) and `/X3/enable` (`std_msgs/Bool`). Diagnostics are `/hover/relative`, `/hover/target`, `/hover/error`, `/hover/command`, and `/hover/status`.

## Tests

```bash
cd ~/drone
source /opt/ros/humble/setup.bash
source install/setup.bash
PYTHONPATH=src/drone_hover python3 -m pytest -q src/drone_hover/test
PYTHONPATH=src/drone_vision python3 -m pytest -q src/drone_vision/test
```

These unit tests validate math and timer behavior. They do not establish Gazebo flight performance. An actual headless integration run should verify the plugin and live topics before tuning.

## Record and analyze an experiment

With Gazebo and the autonomous controller active:

```bash
bag_dir="$HOME/drone_bags/hover_$(date +%Y%m%d_%H%M%S)"
ros2 bag record -o "$bag_dir" /model/x3/odometry /X3/gazebo/command/twist \
  /hover/relative /hover/target /hover/error /hover/command /hover/status
```

Analyze measured bag data:

```bash
ros2 run drone_hover analyze_hover_bag "$bag_dir" --output "$HOME/drone_analysis"
```

The script writes per-axis position/error/command plots, `samples.csv`, and sampled metrics. Because this is sampled telemetry, settling and continuous tolerance duration are only estimated at message sample times. Save a PlotJuggler layout from the application after loading the bag/stream; see [docs/12_plotjuggler.md](docs/12_plotjuggler.md).

## Tune PID

Edit `src/drone_hover/config/pid_params.yaml` and rebuild, or override gains at launch, for example:

```bash
ros2 run drone_hover hover_pid --ros-args -p 'z.gains:=[0.88, 0.0, 0.1]'
```

Tune altitude, X, Y, then all axes; change one coefficient per experiment. Restart the simulation/controller for reproducible origin and state. The built-in defaults are initial gains, not experimentally verified final gains. Use the ROS bag analyzer to compute metrics from actual Gazebo messages.

## Troubleshooting and learning guides

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md), [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md), [CHECKLIST.md](CHECKLIST.md), [TEST_RESULTS.md](TEST_RESULTS.md), and the 14 concept guides in `docs/`.
