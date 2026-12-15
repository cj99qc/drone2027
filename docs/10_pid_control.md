# 10 — PID control

PID turns position error into a velocity request: `u = Kp e + Ki ∫e dt + Kd de/dt`. P drives toward the target, I removes persistent bias, and D damps changing error. The independent X/Y/Z controllers in `hover_pid.py` use gains from `config/pid_params.yaml`; outputs are individually limited to ±1 m/s.

The derivative is low-pass filtered. Conditional integration avoids growing the integral while saturated unless error would unwind saturation. When Ki is zero, I has no effect. Removing P removes restoring response; removing feedback turns control into open-loop motion. Common problems are unit mismatch, noisy D, excess I, saturation and using wall time with simulated data. Change one gain at a time and plot error and command.
