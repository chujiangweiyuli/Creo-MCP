#!/usr/bin/env python3
"""
Creo-MCP Open-Core Python Kernel (v10.0.0-core, Apache-2.0).
Provides transparent, standalone B-Rep CAD construction, STEP inspection,
pairwise B-Rep interference check, basic Gmsh + CalculiX static FEA, and 4-view rendering.
"""
import importlib
import json
import math
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import traceback

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


def _pkg_ver(mod_name: str):
    try:
        m = importlib.import_module(mod_name)
        return getattr(m, "__version__", "installed")
    except Exception:
        return None


def _find_ccx():
    candidates = [
        REPO_ROOT / "solvers" / "calculix" / "calculix_2.22_4win" / "ccx_static.exe",
        shutil.which("ccx_static"),
        shutil.which("ccx"),
    ]
    for c in candidates:
        if c and pathlib.Path(c).is_file():
            return str(c)
    return None


def act_capabilities(_params):
    pkgs = {m: _pkg_ver(m) for m in ["cadquery", "OCP", "gmsh", "numpy", "scipy", "matplotlib"]}
    ccx = _find_ccx()
    return {
        "ok": True,
        "edition": "open-core",
        "version": "10.0.0-core",
        "python": sys.executable,
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "packages": pkgs,
        "calculix_ccx": ccx,
        "pro_v10_binary_present": (REPO_ROOT / "bin" / "creo9-mcp.exe").is_file()
        or (REPO_ROOT / "bin" / "creo9-mcp-win64.zip").is_file(),
        "pro_v10_compiled_kernels": len(list((REPO_ROOT / "server").glob("*.pyd")))
        if (REPO_ROOT / "server").is_dir()
        else 0,
    }


def act_cadquery_build(params):
    import cadquery as cq

    name = str(params["name"]).strip()
    code = str(params["code"])
    out_dir = pathlib.Path(params["output_dir"])
    tol = float(params.get("stl_tolerance", 0.05))
    out_dir.mkdir(parents=True, exist_ok=True)

    ns = {"cq": cq, "cadquery": cq, "math": math}
    exec(compile(code, f"<cadquery:{name}>", "exec"), ns)
    result = ns.get("result")
    if result is None:
        return {"ok": False, "error": "Script must assign final Workplane or Shape to `result`."}

    shape = result.val() if hasattr(result, "val") else result
    step_path = out_dir / f"{name}.step"
    stl_path = out_dir / f"{name}.stl"
    cq.exporters.export(result, str(step_path))
    cq.exporters.export(result, str(stl_path), tolerance=tol)
    bb = shape.BoundingBox()
    return {
        "ok": True,
        "name": name,
        "step_path": str(step_path),
        "stl_path": str(stl_path),
        "volume_mm3": round(float(shape.Volume()), 3),
        "bbox_mm": {
            "x": [round(bb.xmin, 3), round(bb.xmax, 3), round(bb.xlen, 3)],
            "y": [round(bb.ymin, 3), round(bb.ymax, 3), round(bb.ylen, 3)],
            "z": [round(bb.zmin, 3), round(bb.zmax, 3), round(bb.zlen, 3)],
        },
    }


def act_step_inspect(params):
    import cadquery as cq

    step_path = pathlib.Path(params["step_path"])
    if not step_path.is_file():
        return {"ok": False, "error": f"STEP file not found: {step_path}"}
    density = float(params.get("density_g_cm3", 2.7))
    wp = cq.importers.importStep(str(step_path))
    shape = wp.val()
    bb = shape.BoundingBox()
    vol = float(shape.Volume())
    area = float(shape.Area())
    return {
        "ok": True,
        "step_path": str(step_path),
        "volume_mm3": round(vol, 3),
        "surface_area_mm2": round(area, 3),
        "mass_g": round(vol * density / 1000.0, 3),
        "density_g_cm3": density,
        "solids": len(shape.Solids()),
        "faces": len(shape.Faces()),
        "edges": len(shape.Edges()),
        "bbox_mm": {
            "min": [round(bb.xmin, 3), round(bb.ymin, 3), round(bb.zmin, 3)],
            "max": [round(bb.xmax, 3), round(bb.ymax, 3), round(bb.zmax, 3)],
            "size": [round(bb.xlen, 3), round(bb.ylen, 3), round(bb.zlen, 3)],
        },
    }


def act_interference_check(params):
    import cadquery as cq

    paths = [pathlib.Path(p) for p in params["step_paths"]]
    tol = float(params.get("tolerance_mm3", 0.01))
    shapes = []
    for p in paths:
        if not p.is_file():
            return {"ok": False, "error": f"STEP file not found: {p}"}
        shapes.append((p.name, cq.importers.importStep(str(p)).val()))

    clashes = []
    pairs_checked = 0
    for i in range(len(shapes)):
        for j in range(i + 1, len(shapes)):
            pairs_checked += 1
            n1, s1 = shapes[i]
            n2, s2 = shapes[j]
            b1, b2 = s1.BoundingBox(), s2.BoundingBox()
            if (
                b1.xmax < b2.xmin or b2.xmax < b1.xmin
                or b1.ymax < b2.ymin or b2.ymax < b1.ymin
                or b1.zmax < b2.zmin or b2.zmax < b1.zmin
            ):
                continue
            inter = s1.intersect(s2)
            vol = float(inter.Volume()) if inter else 0.0
            if vol > tol:
                clashes.append({"part_a": n1, "part_b": n2, "overlap_mm3": round(vol, 4)})
    return {
        "ok": True,
        "pairs_checked": pairs_checked,
        "interference_count": len(clashes),
        "interferences": clashes,
    }


def _select_nodes(coords, side: str, tol_frac: float = 0.02):
    axis = {"X": 0, "Y": 1, "Z": 2}[side[-1]]
    vals = coords[:, axis]
    span = max(float(vals.max() - vals.min()), 1e-6)
    tol = span * tol_frac
    if side.startswith("-"):
        target = float(vals.min())
        return [i + 1 for i, v in enumerate(vals) if v <= target + tol]
    target = float(vals.max())
    return [i + 1 for i, v in enumerate(vals) if v >= target - tol]


def act_fea_static(params):
    import gmsh
    import numpy as np

    ccx = _find_ccx()
    if not ccx:
        return {"ok": False, "error": "SOLVER_UNAVAILABLE: CalculiX (ccx / ccx_static) not found on PATH or solvers/calculix."}
    step_path = pathlib.Path(params["step_path"])
    if not step_path.is_file():
        return {"ok": False, "error": f"STEP file not found: {step_path}"}

    force_n = float(params["force_n"])
    fix_side = str(params.get("fix_side", "-Z"))
    load_side = str(params.get("load_side", "+Z"))
    load_axis = str(params.get("load_axis", "-Z"))
    E = float(params.get("youngs_mpa", 68900.0))
    nu = float(params.get("poisson", 0.33))
    sy = float(params.get("yield_mpa", 240.0))
    mesh_sz = float(params.get("mesh_size_mm", 4.0))

    with tempfile.TemporaryDirectory(prefix="creo_core_fea_") as tmp:
        tmp_dir = pathlib.Path(tmp)
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            gmsh.model.occ.importShapes(str(step_path))
            gmsh.model.occ.synchronize()
            gmsh.option.setNumber("Mesh.CharacteristicLengthMin", max(0.5, mesh_sz * 0.5))
            gmsh.option.setNumber("Mesh.CharacteristicLengthMax", mesh_sz)
            gmsh.option.setNumber("Mesh.ElementOrder", 1)
            gmsh.model.mesh.generate(3)
            ntags, ncoords, _ = gmsh.model.mesh.getNodes()
            etypes, etags, enodes = gmsh.model.mesh.getElements(3)
        finally:
            gmsh.finalize()

        tag_map = {int(t): idx + 1 for idx, t in enumerate(ntags)}
        coords = np.asarray(ncoords, dtype=float).reshape(-1, 3)
        tet_elems = []
        for et, _, en in zip(etypes, etags, enodes):
            if et == 4:  # C3D4
                arr = np.asarray(en, dtype=int).reshape(-1, 4)
                for row in arr:
                    tet_elems.append([tag_map[int(n)] for n in row])
        if not tet_elems:
            return {"ok": False, "error": "Gmsh produced 0 tetrahedral elements."}

        fix_nodes = _select_nodes(coords, fix_side)
        load_nodes = _select_nodes(coords, load_side)
        dof = {"X": 1, "Y": 2, "Z": 3}[load_axis[-1]]
        sign = -1.0 if load_axis.startswith("-") else 1.0
        f_per_node = sign * force_n / max(len(load_nodes), 1)

        inp = tmp_dir / "job.inp"
        lines = ["*NODE"]
        for i, (x, y, z) in enumerate(coords, 1):
            lines.append(f"{i}, {x:.6f}, {y:.6f}, {z:.6f}")
        lines.append("*ELEMENT, TYPE=C3D4, ELSET=EALL")
        for i, row in enumerate(tet_elems, 1):
            lines.append(f"{i}, {row[0]}, {row[1]}, {row[2]}, {row[3]}")
        lines.append("*NSET, NSET=NFIX")
        lines.extend(str(n) for n in fix_nodes)
        lines.append("*NSET, NSET=NLOAD")
        lines.extend(str(n) for n in load_nodes)
        lines.append("*MATERIAL, NAME=MAT1")
        lines.append("*ELASTIC")
        lines.append(f"{E}, {nu}")
        lines.append("*SOLID SECTION, ELSET=EALL, MATERIAL=MAT1")
        lines.append("*STEP")
        lines.append("*STATIC")
        lines.append("*BOUNDARY")
        lines.append("NFIX, 1, 3, 0.0")
        lines.append("*CLOAD")
        lines.append(f"NLOAD, {dof}, {f_per_node:.6f}")
        lines.append("*NODE PRINT, NSET=NLOAD")
        lines.append("U")
        lines.append("*EL PRINT, ELSET=EALL")
        lines.append("S")
        lines.append("*END STEP")
        inp.write_text("\n".join(lines) + "\n", encoding="utf-8")

        run = subprocess.run([ccx, "job"], cwd=str(tmp_dir), capture_output=True, text=True, timeout=120)
        dat = tmp_dir / "job.dat"
        if run.returncode != 0 or not dat.is_file():
            return {"ok": False, "error": f"CalculiX failed rc={run.returncode}: {(run.stdout + run.stderr)[-600:]}"}

        max_u = 0.0
        max_vm = 0.0
        mode = None
        for ln in dat.read_text(encoding="utf-8", errors="replace").splitlines():
            s = ln.strip()
            if s.startswith("displacements"):
                mode = "U"
                continue
            if s.startswith("stresses"):
                mode = "S"
                continue
            if not s or not s[0].isdigit():
                continue
            parts = s.split()
            try:
                if mode == "U" and len(parts) >= 4:
                    ux, uy, uz = float(parts[1]), float(parts[2]), float(parts[3])
                    max_u = max(max_u, math.sqrt(ux * ux + uy * uy + uz * uz))
                elif mode == "S" and len(parts) >= 8:
                    sxx, syy, szz, sxy, sxz, syz = map(float, parts[2:8])
                    vm = math.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2) + 3.0 * (sxy ** 2 + sxz ** 2 + syz ** 2))
                    max_vm = max(max_vm, vm)
            except ValueError:
                pass

        fos = sy / max_vm if max_vm > 1e-9 else 999.0
        return {
            "ok": True,
            "solver": "Gmsh + CalculiX (Open-Core C3D4 Linear Static)",
            "nodes": len(coords),
            "elements": len(tet_elems),
            "force_n": force_n,
            "max_von_mises_mpa": round(max_vm, 3),
            "yield_mpa": sy,
            "safety_factor_fos": round(fos, 3),
            "max_displacement_mm": round(max_u, 5),
        }


def act_render_4view(params):
    import cadquery as cq
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    import numpy as np

    inp = pathlib.Path(params["input_path"])
    out_png = pathlib.Path(params["output_png"])
    title = str(params.get("title", "Creo-MCP Open-Core 4-View"))
    if not inp.is_file():
        return {"ok": False, "error": f"Input file not found: {inp}"}
    out_png.parent.mkdir(parents=True, exist_ok=True)

    shape = cq.importers.importStep(str(inp)).val()
    verts, tris = shape.tessellate(0.2)
    v_arr = np.array([[v.x, v.y, v.z] for v in verts], dtype=float)
    poly = v_arr[np.asarray(tris, dtype=int)]
    c = (v_arr.min(axis=0) + v_arr.max(axis=0)) * 0.5
    r = max(float((v_arr.max(axis=0) - v_arr.min(axis=0)).max()) * 0.55, 1.0)

    fig = plt.figure(figsize=(12, 9), dpi=150, facecolor="#0f172a")
    fig.suptitle(title, color="#f8fafc", fontsize=14, fontweight="bold")
    views = [("Isometric", 26, -50), ("Front", 0, -90), ("Side", 0, 0), ("Top", 90, -90)]
    for idx, (lbl, elev, azim) in enumerate(views, 1):
        ax = fig.add_subplot(2, 2, idx, projection="3d", facecolor="#1e293b")
        ax.add_collection3d(Poly3DCollection(poly, facecolor="#38bdf8", edgecolor="#0f172a", linewidths=0.15, alpha=0.95))
        ax.set_xlim(c[0] - r, c[0] + r)
        ax.set_ylim(c[1] - r, c[1] + r)
        ax.set_zlim(c[2] - r, c[2] + r)
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(lbl, color="#e2e8f0", fontsize=11)
        ax.set_axis_off()
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(out_png, dpi=150)
    plt.close(fig)
    return {"ok": True, "output_png": str(out_png), "triangles": len(tris)}


DISPATCH = {
    "creo_core_capabilities": act_capabilities,
    "creo_core_cadquery_build": act_cadquery_build,
    "creo_core_step_inspect": act_step_inspect,
    "creo_core_interference_check": act_interference_check,
    "creo_core_fea_static": act_fea_static,
    "creo_core_render_4view": act_render_4view,
}


def main():
    raw = sys.stdin.read().strip()
    if not raw:
        print(json.dumps({"ok": False, "error": "Empty stdin payload"}))
        return
    try:
        req = json.loads(raw)
        fn = DISPATCH.get(req.get("action"))
        if not fn:
            res = {"ok": False, "error": f"Unknown action: {req.get('action')}"}
        else:
            res = fn(req.get("params", {}))
    except Exception as exc:
        res = {"ok": False, "error": str(exc), "traceback": traceback.format_exc()[-1500:]}
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
