# Robot cell: the mobile manipulator, its charging spot, consumables and simulated transfers

**Status (2026-12-12): in progress (PR 70, ping A).** Sterling decided on 2026-12-12 to use a mobile
base, not a fixed arm (DEC-711), and a custom at-line indenter (DEC-524). This folder builds the robot
cell on those decisions: a UR12e-1300 on a MiR250 (Enabled Robotics ER-FLEX 250 top module, Robotiq
Hand-E, RealSense D405), an auto-charging parking spot (MiR Charge 48V), cameras, a fire extinguisher,
every consumable and transfer routed physically, collision checks on every pick, place and drive path,
and MuJoCo runs of the key sequences. Results, clearances, cycle times and video links land here as the
work is pushed.
