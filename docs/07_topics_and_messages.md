# 07 — Topics and messages

ROS topics connect nodes without direct function calls. The plugin consumes `/X3/gazebo/command/twist` (`geometry_msgs/Twist`) and `/X3/enable` (`std_msgs/Bool`), and publishes `/model/x3/odometry` (`nav_msgs/Odometry`). The controller publishes `/hover/relative`, `/hover/target`, `/hover/error` (`Vector3Stamped`), `/hover/command` (`TwistStamped`) and `/hover/status` (`String`).

Twist carries linear and angular velocity. Odometry carries pose, child-relative twist, frame IDs and timestamp. A topic name alone does not guarantee correct type, QoS, units, or frame. Removing odometry feedback breaks closed-loop position control. Inspect with `ros2 topic info -v` and `ros2 topic echo --once`; then compare command and response.
