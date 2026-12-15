# 08 — Coordinate frames

Frames give vector components meaning. This model uses world ENU axes (x east, y north, z up) and a body frame attached to `base_link`. The plugin interprets linear Twist in the body frame and rotates it into world coordinates. The controller's target offsets are in the odometry world frame; by default it rotates the desired world velocity into body axes with the inverse unit quaternion.

For quaternion `q`, vector transformation is `v_world = R(q) v_body`; inverse uses `R(q)ᵀ`. Odometry pose is world-frame; child frame names the body-frame twist. A wrong transform makes a vehicle move in a different direction after yaw. Experiment: yaw approximately +90°, command body +x, and observe that world motion is approximately +y.
