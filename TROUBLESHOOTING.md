# Troubleshooting

## Gazebo reports that the plugin cannot load

Rebuild and source the workspace. Launch sets `GAZEBO_PLUGIN_PATH`; inspect dependencies with `ldd "$(ros2 pkg prefix drone_gazebo)/lib/libhover_velocity.so" | grep 'not found'`. Confirm `gazebo --version` reports 11.x.

## No odometry

Check Gazebo plugin load output, then `ros2 topic list -t` and `ros2 topic info -v /model/x3/odometry`. Confirm the model spawned and the plugin finds `base_link`. `/clock` should advance when simulation is running.

## Controller reports stale odometry or timestamp errors

Confirm `use_sim_time:=true` and advancing Gazebo time. Paused simulation stops updates and the wall watchdog intentionally sends zero. A backward clock reset requires restarting the controller (and ideally the simulation).

## Drone does not move as expected

Check `/hover/status`, command publisher count, command topic, frame IDs, quaternion, and whether teleop is still publishing. Command values are body-frame linear velocities in m/s. The simple plant clips commands and cannot represent real rotor dynamics.

## GUI unavailable or slow

Use `gui:=false`. Keep builds serial on low-memory machines. The simulation may run slower than real time; all controller dt and pass timing use simulation stamps.

## Launch fails with package not found

Source both `/opt/ros/humble/setup.bash` and `~/drone/install/setup.bash` in the same terminal. Rebuild after source/config edits.
