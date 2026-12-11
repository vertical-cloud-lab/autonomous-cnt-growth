# Structural FEA and modal analysis (Run 4 of the simulation wave)

**Status (2026-12-11): in progress.** Simulation, not measurement: nothing here has been validated against
the built bench, which does not exist yet.

Question: does the growth bench (McMaster 30 mm T-slot frame, 1/2 in. deck, 1/4 in. shelf, cell stands,
furnace platform, gas panel) carry its dead load, the robot's hand-off and collision loads, someone leaning on
it and an earthquake with acceptable deflection and stress, and do its modes sit clear of the pump, fans and
floor vibration so that the in-situ imaging and the mechanical module are not disturbed? Decides where the
frame needs bracing, gussets or isolation (owner of the decision: Sterling, with the growth and mechanical
tasks).

Files so far:
- [`geometry.py`](geometry.py): imports the growth model's `build()` and the frame's `layout()`; writes
  every part's mass, center of mass and support to [`out/geometry.json`](out/geometry.json) and
  [`out/masses.md`](out/masses.md).
- [`literature/edison/`](literature/edison/): the Edison queries (the key was refused, see its README).

Rerun (Python 3.12, from the repo root):

    /opt/hostedtoolcache/Python/3.12.*/x64/bin/python3 -m venv /tmp/sv
    PIP_TIMEOUT=600 PIP_RETRIES=2 /tmp/sv/bin/pip install cadquery==2.8.0 numpy scipy matplotlib pyyaml \
        sectionproperties gmsh meshio pyvista imageio imageio-ffmpeg
    sudo apt-get install -y calculix-ccx gmsh ffmpeg
    /tmp/sv/bin/python simulation/structural/geometry.py
