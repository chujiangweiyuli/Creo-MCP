# Solver Benchmarks, Convergence Standards & Uncertainty Disclosure (`creo9-mcp` v9.0.0)

All simulations in `creo9-mcp` v9.0.0 enforce **`STRICT_REAL_SOLVE = True`**: real industrial/scientific C++ solvers execute every physics calculation, and no empirical toy formulas are allowed to masquerade as FEA/DEM/CFD results (Requirements E01, E02, E16).

## 1. Structural & Thermal FEA Benchmarks (Gmsh 5.0 + CalculiX 2.22)

| Benchmark Case | Exact Analytical Solution | Acceptance Gate | Verification Method |
|---|---|---|---|
| Uniform Axial Rod (`E07`) | `u = F·L / (E·A)`, `R = F` | Relative error `<= 1.0%` | CalculiX C3D10 `*STATIC` |
| Slender Cantilever Beam (`E07`) | `w = F·L^3 / (3·E·I)` | Relative error `<= 3.0%` | CalculiX C3D10 `*STATIC` |
| 1D Plane-Wall Conduction (`E11`) | `Q = k·A·ΔT / L` | Relative error `<= 2.0%` | CalculiX `*HEAT TRANSFER` |
| Mesh Convergence (`E06` / `creo_fea_nonlinear`) | `h`, `0.74h`, `0.56h` refinement | Last-step `Δσ <= 2.5%` -> `HIGH` trust | Auto 2–3 level C3D10 |
| Elastoplastic / Centrifugal / Transient (`E09`/`V9`) | `*PLASTIC + *NLGEOM`, `*DLOAD CENTRIF`, `*DYNAMIC` | Converged increment + PEEQ / SF reported | `ccx_static` / `ccx_dynamic` |
| Rotor Critical Speed (`V9`) | CalculiX `*FREQUENCY` + ISO 1940-1 (`G2.5`/`G6.3`) | `op_rpm < 0.75 * f_crit1` subcritical | `creo_rotor_dynamics` |

## 2. Real Material Fracture DEM & Granular Sieving (Sandia LAMMPS `30 Sep 2026`)

- **Fracture DEM (`creo_dem_simulation`)**:
  - Uses Sandia LAMMPS `BPM` package (`atom_style bpm/sphere`, `bond_style bpm/spring`, `pair_style bpm/spring`, `fix nve/bpm/sphere`).
  - Automatic 2-resolution particle convergence check (`dp` vs `0.82*dp`).
  - **Calibration & Uncertainty Disclosure (`E16`)**: When running on literature-prior polymer constants (`PLA`, `PETG`, `ABS`, `PA6_NYLON`, `PA6_CF`, `PC`, `PP`, `HDPE`), responses explicitly mark `calibration_status = "UNCALIBRATED_LITERATURE_PRIOR"` with a `±25%` force/torque uncertainty notice until calibrated against a physical 3-point bend or shear specimen.
- **Vibratory Double-Deck Sieving (`creo_particle_flow`)**:
  - Uses Sandia LAMMPS `GRANULAR` (`pair_style gran/hertz/history`) + `fix rigid/small molecule` for elongated multi-sphere strips (`long-strip bypass` testing) on discrete wire-mesh decks.

## 3. Purpose-Driven 3D Functional Validation (`creo_functional_validation`)

- Computes exact 3D Euclidean Distance Transform (`scipy.ndimage.distance_transform_edt`) over watertight voxelized CAD geometry and runs a **max-min bottleneck widest-path Dijkstra BFS** from inlet to outlet.
- Directly detects zero-interference functional defects (such as a `2.0 mm` discharge slot choking `4.0 mm` target granules) with exact choke-point coordinates `(x, y, z)`.

## 4. Freeform Surface Audit Gate (`G01–G11` / `Body12` Regression Standard)

- Retains exact legacy 40×24 regression check (`local3.stp = 57`, `v7_test.stp = 75`) in parallel with physical arc-length/area-weighted crease region clustering across all trimmed faces (`creo_curvature_zebra_diagnose`).
- Independent multi-face frozen source-spline fit + inward ray wall-thickness audit (`creo_surface_source_fit_audit`) evaluates outer and inner layers separately, tracks every excluded point, proves exact geometric infeasibility when source curves conflict with uniform shell thickness, and outputs two explicitly labeled engineering options (`Option A` vs `Option B`) without silently altering wall thickness or dropping curves.
