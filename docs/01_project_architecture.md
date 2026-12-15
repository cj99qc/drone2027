# 01 — Project architecture

## What and why

The workspace separates the robot's shape, simulator integration, and flight logic. This keeps the visual model reusable and lets the PID node be studied independently of Gazebo.

## How it works here

`drone_description` owns Xacro and RViz assets. `drone_gazebo` owns the Classic world, C++ model plugin, and simulator/teleop launch files. `drone_hover` owns the Python controller, gains, autonomous launch, and experiment tools. Gazebo's plugin publishes odometry and consumes Twist directly through native `gazebo_ros`; no bridge process is used.

The closed loop is `odometry → relative position error → PID velocity → Twist → Gazebo forces → new odometry`. The plugin models commanded translational velocity as a first-order force response, so `F = m a` and gravity compensation keep the body near hover. Fixed rotor visuals do not produce thrust.

## Equations and implementation

For each axis, `e = target − measured`, `v = Kp e + Ki ∫e dt + Kd de/dt`. Find this loop in `drone_hover/drone_hover/hover_pid.py`; the simulated plant is in `drone_gazebo/velocity.cpp`.

Removing the plant feedback and moving a visual model along a prerecorded path would not test control. Common mistakes include treating this model as a real rotorcraft, using mismatched frames, and claiming measured performance from a model-only test.

## Experiment

Send a brief positive body-x velocity and observe `/model/x3/odometry`; stop the command and watch the velocity decay. Then turn yaw and repeat to see the body/world frame relationship.
