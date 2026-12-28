# Third-Party Components & Redistribution Boundaries (`Creo-MCP` v10.0.0)

> **Redistribution Boundary:**
> This repository distributes precompiled `Creo-MCP` v10.0.0 runtime binaries (`bin/creo9-mcp-win64.zip` and `server/*.pyd`), helper scripts, documentation, and public showcase media.
> **Third-party PTC Creo Parametric / TOOLKIT SDK binaries and headers (`protoolkit_NU.lib`, `Pro*.h`, `creo9_bridge_daemon.exe`) are NOT redistributed in this repository.** `Creo-MCP` does not perform any third-party software license checks; it connects purely technically to your locally installed Creo environment configured via `CREO_DIR`.

| Component | Role in `Creo-MCP` v10.0.0 | Version Tested | License | Bundled? |
|---|---|---|---|---|
| `Creo-MCP` Core Binaries | Compiled MCP Server & Python Kernels (`164` tools) | 10.0.0 | Proprietary / Binary Release | Yes (Compiled) |
| **PTC Creo Parametric / TOOLKIT** | Local CAD kernel & GUI/Headless bridge target | 9.0+ | Commercial Proprietary (PTC) | **NO** (User-local) |
| **Sandia LAMMPS** (`BPM`, `GRANULAR`) | Fracture DEM & vibratory sieving | 30 Sep 2026 | GPL-2.0 | Optional external binary |
| **CalculiX (`ccx`)** | Static, Nonlinear, Transient, Modal, Thermal FEA | 2.22 | GPL-2.0 | Optional external binary |
| **Gmsh** | 3D `C3D10` tetrahedral meshing | 5.0.0 | GPL-2.0+ | Python pip (`gmsh`) |
| **MuJoCo** | Rigid-body multi-body dynamics | 4.2.0 | Apache-2.0 | Python pip (`mujoco`) |
| **SU2** | Optional CFD airflow | 8.6.0 | LGPL-2.1 | Optional external binary |
| **CadQuery / OpenCASCADE / VTK** | B-Rep CAD, Live 3D Studio, surface audit | 2.8 / OCCT 7.8 | Apache-2.0 / LGPL-2.1 / BSD | Python pip |
| **SciPy / NumPy / Matplotlib / trimesh** | Numerical computing, 3D EDT, visualization | Latest | BSD / MIT | Python pip |
