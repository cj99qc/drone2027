# 15 — Camera, QR feedback, and RL observations

## What and why

The forward camera produces timestamped images. A QR detector decodes labels and reports where each code appears in the image. This gives a later learning policy a compact visual observation without making the perception node control the vehicle.

## How it works in this workspace

`drone_description/urdf/x3.urdf.xacro` mounts a 640×480, 10 Hz Gazebo Classic camera to `base_link`. The native `libgazebo_ros_camera.so` plugin publishes `/X3/camera/image_raw` and `/X3/camera/camera_info` as ROS 2 topics; no bridge is used. The practice world contains a static, front-facing `X3-TARGET-001` QR panel at (2, 0, 0.6) m.

The camera plugin uses ROS 2 namespace and topic-remapping parameters documented in the [gazebo_ros camera migration guide](https://github.com/ros-simulation/gazebo_ros_pkgs/wiki/ROS-2-Migration:-Camera).

`drone_vision/qr_detector.py` uses OpenCV's WeChat QR decoder when available and otherwise falls back to `QRCodeDetector`. It publishes:

- `/X3/qr/data` (`std_msgs/String`): matching decoded payload, or empty string when no target is currently decoded.
- `/X3/qr/detections` (`vision_msgs/Detection2DArray`): decoded QR detections with pixel bounding boxes and payload labels.
- `/X3/qr/observation` (`std_msgs/String`): JSON with image timestamp/frame, target visibility, payloads, pixel centers, and normalized centers/box size. This topic explicitly reports `target_visible: false` when absent.
- `/X3/qr/image_annotated` (`sensor_msgs/Image`): debug view with QR outlines and payloads.

Normalized center is defined as `x_n = 2u/W − 1`, `y_n = 2v/H − 1`. Thus center is (0,0), right/down are positive, and values near ±1 lie near the image edge. Bounding-box size is divided by image width/height. No distance or world position is inferred from a single monocular image; range requires depth, calibrated pose estimation, or additional assumptions.

## Launch and inspect

```bash
source /opt/ros/humble/setup.bash
source ~/drone/install/setup.bash
ros2 launch drone_vision perception.launch.py gui:=true
```

Watch the machine-readable observation and decoded string:

```bash
ros2 topic echo /X3/qr/observation
ros2 topic echo /X3/qr/data
ros2 topic hz /X3/camera/image_raw
ros2 run rqt_image_view rqt_image_view /X3/qr/image_annotated
```

Record a short labeled-data session with synchronized inputs and feedback:

```bash
bag_dir="$HOME/qr_run_$(date +%Y%m%d_%H%M%S)"
ros2 bag record -o "$bag_dir" /X3/camera/image_raw /X3/camera/camera_info \
  /X3/qr/observation /X3/qr/detections /X3/gazebo/command/twist \
  /model/x3/odometry
```

Raw 640×480 RGB images use substantial disk space; keep initial captures short and check bag size.

To target a particular code, pass `target_payload:=X3-TARGET-001`. For a separate detector process while simulation is already running, use `ros2 launch drone_vision qr_detection.launch.py`. To pair the perception node with autonomous position control, use `ros2 launch drone_vision autonomous_perception.launch.py`.

## Relationship to reinforcement learning

The observation is a perception input, not an RL policy or action. A later Gym-style environment can map the normalized center, bounding-box size, payload identity, odometry, and a `visible` flag into its observation space. Actions should be bounded velocity or attitude commands; rewards can combine target-centering, approach progress, collision penalties, and safe termination. Record image observations, actions, rewards, episode boundaries and simulation timestamps together so episodes can be replayed.

The current feedback is simulation-only. OpenCV's decoded/not-decoded indicator is not a calibrated probability; the `confidence` field is a binary decoded marker. Real camera training needs domain randomization and evaluation on held-out lighting, blur, scale, angle, occlusion, and backgrounds. Do not treat an absent detection as proof that the QR is outside the camera field of view.

## Small experiment and common mistakes

Launch perception without autonomous control. The QR board is positioned in front of the drone at startup. Check that its payload is decoded and `center_norm` is near zero. Then rotate the drone slightly and observe the horizontal image error. Check the topic's `frame_id` and timestamp before using the data in a policy.

Common mistakes include interpreting normalized image coordinates as metres, assuming the binary confidence is probabilistic, ignoring message timestamps, and training on only one fixed marker/background.
