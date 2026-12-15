# 02 — ROS 2 packages

An ament package is a discoverable build/runtime unit. CMake builds the Gazebo C++ plugin and installs worlds/launch files; ament_python installs the controller entry point and its YAML/launch assets. The package manifests state build and runtime dependencies so colcon can order work.

Project locations: `src/drone_description`, `src/drone_gazebo`, and `src/drone_hover`. If a dependency is omitted, a clean machine may fail to build or launch despite a developer's sourced environment hiding the omission. Use `ros2 pkg prefix drone_gazebo` and `ros2 pkg executables drone_hover` to inspect the installed result.

Build experiment: change one plugin comment, run `colcon build --packages-select drone_gazebo --executor sequential`, source `install/setup.bash`, and inspect the package prefix.
