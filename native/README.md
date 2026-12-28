# Local Creo Bridge Directory (`native/`)

Third-party PTC Creo Parametric / TOOLKIT SDK files are not redistributed in this public repository.

To enable live Creo Parametric CAD connectivity (in addition to all standalone OpenCASCADE / Gmsh / CalculiX / LAMMPS / MuJoCo / VTK Live Studio tools), place your locally compiled Creo bridge binaries here:
- `native/creo9_bridge_daemon.exe`
- `native/creo9_bridge.dll` (optional, for in-process GUI plugin)

Once present and `CREO_DIR` points to your local Creo installation directory (e.g. `D:/PTC/Creo 9.0.0.0`), `bin/creo9-mcp.exe` automatically detects and connects to it.
