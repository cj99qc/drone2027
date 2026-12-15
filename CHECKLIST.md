# Development checklist

## Phase 1 — Environment and project audit
- [x] Inspect workspace, dependencies, ROS/Gazebo versions, packages and all source files.
- [x] Record initial findings in DEVELOPMENT_LOG.md.

## Phase 2 — Professional ROS 2 structure
- [x] Add drone_description package and reusable model description.
- [x] Migrate hover_classic plugin/world into drone_gazebo, preserving plugin behavior.
- [x] Keep drone_hover as the controller package with standard metadata and configuration.

## Phase 3 — Launch files
- [x] Implement simulation, teleop and autonomous launch files with arguments and readiness checks.

## Phase 4 — Simulation and physics
- [x] Document physical assumptions and verify plugin topics, frames, timestamps, timeout, gravity and update rate by source inspection.

## Phase 5 — PID position controller
- [x] Harden timestamps, stale-data behavior, anti-windup, filtering, saturation, exclusivity and telemetry.
- [x] Add YAML parameters and relative target support.

## Phase 6 — Automated testing and tuning
- [x] Add unit tests and run resource-conscious package builds and direct pytest.
- [x] Attempt real headless Gazebo integration; sandbox blocked DDS socket creation before model spawn.
- [ ] Tune and repeat measured trials outside the managed socket sandbox.

## Phase 7 — Telemetry and visualization
- [x] Add status/command telemetry, bag/analysis tooling, and PlotJuggler instructions. Saving a native layout needs an application session.

## Phase 8 — Educational documentation
- [x] Write all 14 requested concept guides.

## Phase 9 — Final deliverables
- [x] README, TEST_RESULTS and TROUBLESHOOTING; outcomes and limitations recorded.

## Camera and QR feedback extension
- [x] Add a forward Gazebo Classic camera and ROS 2 image/camera-info topics.
- [x] Add a visible static QR training target to the practice world.
- [x] Add QR decoding, structured detections, normalized image observations, and annotated output.
- [x] Add perception-only and autonomous-plus-perception launch compositions.
- [x] Verify the bundled QR image decodes with the installed OpenCV WeChat QR decoder and test observation math.
- [ ] Complete colcon build/install of `drone_vision` and run camera sensor/detector end-to-end in Gazebo outside the socket-restricted sandbox.
