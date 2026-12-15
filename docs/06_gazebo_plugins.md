# 06 — Gazebo plugins

A model plugin attaches code to a Gazebo model and receives world update callbacks. `drone_gazebo/velocity.cpp` uses native ROS 2 through `gazebo_ros::Node`; it subscribes to command and enable topics and publishes odometry. `GAZEBO_PLUGIN_PATH` is set by launch to the installed package library directory.

Commands expire after 0.5 simulation seconds. `/X3/enable` defaults true; false clears the goal and stops lift, so the vehicle falls. Force acts on the base link. Odometry pose is world-frame, twist is child/body-frame, and header time is Gazebo simulation time.

Without this plugin there is no ROS interface or controlled plant. Typical failures are a missing shared library, wrong Gazebo major version, missing link name, and topic/frame disagreement. Check `ldd` for unresolved libraries and Gazebo's first plugin load error; publish a short command and inspect both odometry pose and twist.
