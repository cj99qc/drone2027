# 05 — Gazebo physics

Gazebo Classic integrates rigid-body forces in a world with gravity and collisions. `practice.world` sets gravity to −9.81 m/s² and a 1 ms maximum step with a 500 Hz requested update rate; the plugin emits odometry at about 50 Hz. The machine can run slower than real time.

This is an idealized 1 kg velocity/attitude plant. For desired body velocity `v_d`, it applies `F = 5 (R v_d − v) + (0,0,mg)` in world coordinates. A simple torque term damps roll/pitch/yaw. There are no propeller forces, motor lag, rotor mixing, battery, aerodynamic drag, or realistic flight envelope. Gravity compensation is part of this practice plant.

Removing the plugin leaves a passive body that falls. Common mistakes: asserting realistic flight, confusing simulation update frequency with odometry rate, and assuming commands directly teleport the body. Experiment with a low velocity pulse while plotting measured velocity.
