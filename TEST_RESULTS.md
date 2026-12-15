# Test results

## Environment

- Ubuntu 22.04.5, ROS 2 Humble, Gazebo Classic 11.14.0.
- Serial colcon builds compiled `drone_gazebo`; the latest Gazebo package build also installed the QR model assets.
- Camera Xacro output parsed with `check_urdf`; model has camera_link and camera_optical_frame.
- Practice world and QR model XML parsed successfully.
- The bundled QR target decoded as `X3-TARGET-001` using the installed OpenCV WeChat QR decoder.

## Current status

- [x] Gazebo package build, including QR model assets.
- [x] PID and vision unit tests: 9 passed total (5 + 4).
- [x] QR detector launch argument evaluation; perception launch descriptions generated.
- [ ] Complete colcon build/install of the new `drone_vision` package (build subprocess stalled in this managed environment).
- [x] Attempted headless Gazebo launch; blocked before model spawn by sandbox DDS socket restrictions.
- [ ] Three repeated 10-second all-axis tolerance measurements.

The headless launch started `gzserver`, robot_state_publisher, and `spawn_entity.py`, but DDS socket setup failed with `Operation not permitted` / `getifaddrs` denied by this managed execution sandbox. Gazebo exited before the model spawned. The camera stream, ROS QR topics, detector in Gazebo, and RL-style bag recording therefore remain unverified end to end. No physical flight metrics or tuned final gains are claimed. Any pass reported before those checks is not established.
