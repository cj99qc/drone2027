# 13 — Testing and debugging

Tests are layered: Python unit tests validate arithmetic and edge cases; colcon validates packaging/build; Gazebo integration verifies plugin load, ROS topics and physics. Only the last layer can support measured simulation claims. Run unit tests with `PYTHONPATH=src/drone_hover python3 -m pytest -q src/drone_hover/test`.

For failures, check `ros2 topic list -t`, odometry stamps, `ros2 topic info -v`, Gazebo plugin messages, and `ldd` on the plugin. If the GUI is unavailable use `gui:=false`. Low-memory builds use `MAKEFLAGS=-j1 CMAKE_BUILD_PARALLEL_LEVEL=1`. Do not infer success from a node starting or from offline plant math.
