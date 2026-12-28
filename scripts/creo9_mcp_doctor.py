#!/usr/bin/env python3
"""
Creo-MCP v10.0.0 Environment Doctor & Local Creo Path Auto-Detector.
Purely technical environment check: detects local Creo Parametric 7.0-11.0 paths,
compiled bin/creo9-mcp.exe, server/*.pyd kernels, optional native bridge binary,
Python 3.12 CAD/CAE packages, and optional physics solvers.
"""
import importlib
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def detect_creo_installs():
    found = []
    seen = set()
    env_dir = os.environ.get("CREO_DIR")
    candidates = []
    if env_dir:
        candidates.append(Path(env_dir))
    for drv in ["C", "D", "E", "F"]:
        for base in [Path(f"{drv}:/PTC"), Path(f"{drv}:/Program Files/PTC")]:
            if base.exists():
                for child in sorted(base.glob("Creo *")):
                    candidates.append(child)
    for c in candidates:
        cf = c / "Common Files"
        pbin = c / "Parametric" / "bin" / "parametric.exe"
        if (cf.exists() or pbin.exists()) and str(c).lower() not in seen:
            seen.add(str(c).lower())
            found.append({
                "path": str(c),
                "parametric_exe": str(pbin) if pbin.exists() else None,
                "protoolkit_present": (cf / "protoolkit").exists(),
            })
    return found


def check_exe(paths, version_args=None):
    for p in paths:
        if p and Path(p).is_file():
            ver = "installed"
            if version_args:
                try:
                    pr = subprocess.run([str(p)] + version_args, capture_output=True, text=True, timeout=6, errors="replace")
                    out = (pr.stdout + "\n" + pr.stderr).strip().splitlines()
                    if out:
                        ver = out[0][:120]
                except Exception:
                    pass
            return {"available": True, "path": str(p), "version": ver}
    return {"available": False, "path": None, "version": None}


def main():
    creo_list = detect_creo_installs()
    mcp_exe = check_exe([REPO_ROOT / "bin" / "creo9-mcp.exe"])
    mcp_zip = (REPO_ROOT / "bin" / "creo9-mcp-win64.zip").is_file()
    pyds = sorted([p.name for p in (REPO_ROOT / "server").glob("*.pyd")])
    daemon = check_exe([REPO_ROOT / "native" / "creo9_bridge_daemon.exe"])
    lammps = check_exe([REPO_ROOT / "solvers" / "lammps" / "bin" / "lmp.exe", shutil.which("lmp")], ["-h"])
    ccx = check_exe([REPO_ROOT / "solvers" / "calculix" / "calculix_2.22_4win" / "ccx_static.exe", shutil.which("ccx_static")], ["-v"])
    su2 = check_exe([REPO_ROOT / "solvers" / "su2" / "bin" / "SU2_CFD.exe", shutil.which("SU2_CFD")])

    py_pkgs = {}
    for mod in ["cadquery", "OCP", "scipy", "numpy", "gmsh", "mujoco", "trimesh", "networkx", "matplotlib", "imageio", "ezdxf"]:
        try:
            m = importlib.import_module(mod)
            py_pkgs[mod] = getattr(m, "__version__", "installed")
        except Exception:
            py_pkgs[mod] = None

    recs = []
    if not mcp_exe["available"] and mcp_zip:
        recs.append("Run: powershell -ExecutionPolicy Bypass -File scripts/setup.ps1 (unpacks bin/creo9-mcp.exe)")
    if sys.version_info[:2] != (3, 12):
        recs.append(f"Current Python is {sys.version_info.major}.{sys.version_info.minor}; use Python 3.12 to load server/*.cp312-win_amd64.pyd.")
    if not creo_list:
        recs.append("No Creo path auto-detected. Set CREO_DIR environment variable to your local Creo installation.")
    if not daemon["available"]:
        recs.append("Optional live Creo bridge missing: place your local creo9_bridge_daemon.exe in native/ (see native/README.md).")
    missing_py = [k for k, v in py_pkgs.items() if v is None]
    if missing_py:
        recs.append(f"Install missing Python packages: pip install {' '.join(missing_py)}")

    print(json.dumps({
        "ok": True,
        "server_version": "10.0.0",
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "python": sys.executable,
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "mcp_binary": mcp_exe,
        "compiled_kernels_count": len(pyds),
        "compiled_kernels": pyds,
        "creo_installations": creo_list,
        "native_bridge": daemon,
        "solvers": {
            "lammps_dem": lammps,
            "calculix_fea": ccx,
            "su2_cfd": su2,
            "gmsh": {"available": bool(py_pkgs["gmsh"]), "version": py_pkgs["gmsh"]},
            "mujoco": {"available": bool(py_pkgs["mujoco"]), "version": py_pkgs["mujoco"]},
        },
        "python_packages": py_pkgs,
        "recommendations": recs,
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
