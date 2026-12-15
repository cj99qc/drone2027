# Development log

## Initial audit — 2026-12-14

- Workspace: `/home/amith/drone`; ROS 2 Humble under `/opt/ros/humble`; Ubuntu 22.04; Gazebo Classic 11.14.0. The machine reports 8 CPUs and 11 GiB RAM. Use serial or low-parallelism builds.
- The source tree initially contained `drone_hover` (ament_python) and `hover_classic` (ament_cmake), plus `src/check.py`. Existing build/install output was present. This directory is not a git repository.
- Installed runtime/development dependencies include `gazebo_ros`, `gazebo_dev`, Xacro, robot_state_publisher, PlotJuggler ROS, and ROS 2 Humble. The Gazebo Classic headers and library were found by CMake.
- Read all source and package files: `src/README.md`, `src/check.py`, the Classic plugin/world/CMake/package files, and the Python controller/package/setup files.
- Existing Classic model is a 1 kg rigid body with static rotor visuals. The plugin applies world-frame force proportional to velocity error and ideal gravity compensation, with a simple attitude torque response. It is an idealized velocity/attitude practice model, not a rotor-based quadcopter. Gravity is -9.81 m/s², nominal update/odometry rate is 50 Hz, command timeout is 0.5 s, and enable defaults true.
- Existing controller uses relative position targets, timestamp-derived dt, filtered derivative, bounded output and basic conditional integration. It lacks required config YAML, extensive telemetry/status, launch integration, analysis/recording tooling, and comprehensive invalid time/parameter checks. Its body-frame conversion means desired velocity is rotated into vehicle coordinates, consistent with the plugin's world force conversion.
- Existing check.py includes offline math/XML checks and a simplified lag model; it is not a Gazebo integration or flight test.
- The actual project workspace is `/home/amith/drone` (`~/drone`).

## Implementation progress

Audit findings recorded before implementation. The existing `hover_classic` package was migrated into `drone_gazebo`; its plugin behavior was retained and its world moved under `worlds/`. The new Xacro model has a base, fixed visual arms/rotors, collision, inertial data, and plugin hook. Added simulation/teleop/autonomous launch files, YAML gains, hardened controller, telemetry, bag analyzer, and all 14 concept guides.

Validation to date:

- `drone_gazebo` C++ plugin compiled and linked against Gazebo Classic 11.14.
- A serial colcon build completed successfully for all three packages before the final launch/controller edits.
- `xacro src/drone_description/urdf/x3.urdf.xacro` plus `check_urdf` passed and reported the expected base and fixed links.
- `PYTHONPATH=src/drone_hover python3 -m pytest -q src/drone_hover/test/test_control_math.py`: 5 passed.
- `ros2 launch ... --show-args` passed for simulation, teleop, and autonomous launch files after fixing helper import and target parameter typing.
- A real headless launch started `gzserver`, robot_state_publisher, and spawn_entity, but Gazebo and ROS nodes could not create DDS UDP sockets (`Operation not permitted`, `getifaddrs` denied by the execution sandbox). Gazebo exited before spawning the model. Therefore no live odometry, PID flight, bag, PlotJuggler capture, or physical measurements are available here.
- The initial `colcon test` command found zero registered tests in this ROS installation; unit tests were run directly through pytest. A later build invocation stalled in the execution sandbox while generating package environment hooks; it was stopped.

No final tuned gains or flight success are claimed. See TEST_RESULTS.md and CHECKLIST.md.

## Camera and QR feedback — 2026-12-15

- Added a forward-mounted 640×480, 10 Hz Gazebo Classic camera with `libgazebo_ros_camera.so`, optical TF frame, ROS image and camera-info topics.
- Added a static textured QR target (`X3-TARGET-001`) in the practice world and configured its package-local model search path.
- Added `drone_vision` with OpenCV WeChat QR decoding when available, `vision_msgs/Detection2DArray`, JSON observation feedback, decoded payload string, and annotated image output. The JSON includes timestamp, frame ID, payload, visibility, pixel center and normalized image coordinates; it does not claim monocular range.
- Added perception-only and autonomous-plus-perception launches and the 15th educational guide.
- Installed OpenCV check: the basic `QRCodeDetector` emits “Library QUIRC is not linked” on this machine, but the OpenCV WeChat decoder successfully decoded the bundled sample as `X3-TARGET-001`. A unit test now covers that decode.
- Camera Xacro/URDF passed `xacro` and `check_urdf`; world and model XML parsed; QR observation tests passed (4 tests); QR launch argument parsing passed.
- `drone_gazebo` rebuilt successfully with the QR model assets. Repeated colcon attempts for the new Python package stalled during the managed build subprocess; direct setup metadata and source tests pass. The sandbox also prevents DDS UDP sockets, so the camera stream and QR detector cannot be exercised live here.
