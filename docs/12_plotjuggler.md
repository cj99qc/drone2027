# 12 — PlotJuggler

PlotJuggler streams ROS topics or opens recorded data. Launch with `enable_plotjuggler:=true`, or run `ros2 run plotjuggler plotjuggler`. Add `/hover/relative`, `/hover/target`, `/hover/error`, and `/hover/command`; compare x/y/z channels and save the layout through PlotJuggler's own Save Layout action. The ROS message fields appear under `vector/x`, `vector/y`, `vector/z` or `twist/linear/*`.

The layout format differs between PlotJuggler versions, so save it from the installed application. Without plotting, tuning lacks an easy way to distinguish slow response, overshoot and saturation. Experiment by plotting target and relative z on one panel and z error on another.
