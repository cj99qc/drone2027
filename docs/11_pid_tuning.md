# 11 — PID tuning

Tune Z first, then X, Y, and combined XYZ. Begin with provided gains; change one coefficient per trial. Raise P gradually for slow response, use D sparingly to damp overshoot, and add I only for repeatable steady bias after checking frames and model limits.

Rise/settling time, overshoot, steady-state error and RMSE require actual recorded odometry. A pass requires all axes within ±0.2 m at once for 10 simulation seconds; any excursion resets the timer. The controller reports this only from live odometry. Unit tests and simplified plant calculations are not flight evidence. Restart Gazebo and controller between trials; do not tune against data with resets or competing publishers.
