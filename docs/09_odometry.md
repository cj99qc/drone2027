# 09 — Odometry

Odometry estimates a body's pose and velocity over time. Here Gazebo supplies ground-truth-like simulated state, not a sensor fusion estimate. The plugin stamps messages with simulation time, sets `world` and `base_link`, places pose in world coordinates, and rotates linear/angular velocity into the child frame.

The controller captures the first valid position as origin and defines `target = origin + offset`. Duplicate stamps are ignored; backward time and frame changes stop the command; large gaps reset derivative/integral history; stale updates cause zero velocity. Without timestamps, `dt` cannot be measured reliably. Check frame IDs, quaternion norm, stamp progression and topic rate before tuning.
