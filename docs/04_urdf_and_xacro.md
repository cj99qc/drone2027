# 04 — URDF and Xacro

URDF describes links and joints; Xacro adds reusable macros and parameters before producing URDF XML. `drone_description/urdf/x3.urdf.xacro` describes the base, visual arms/rotors, mass and inertia, and the Classic model plugin hook. Fixed rotor links exist for appearance and TF only.

The rigid body mass is 1 kg and diagonal inertia is 0.02, 0.02, 0.032 kg·m². Inertia controls rotational response; a zero or implausible inertia can destabilize physics. The model's collision is a box, not the visual rotor envelope.

Without the model description, spawn and visualization duplicate geometry. Common errors include mismatched link names, invalid inertia, missing collision, and confusing visual geometry with aerodynamic surfaces. Run `xacro .../x3.urdf.xacro` and inspect the output; change a rotor visual color and confirm TF/model geometry.
