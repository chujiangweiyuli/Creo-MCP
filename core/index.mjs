#!/usr/bin/env node
/**
 * Creo-MCP Open-Core Edition (v10.0.0-core, Apache-2.0)
 *
 * Clean, zero-dependency, 100% open-source standalone CAD & basic FEA MCP server.
 * Runs cross-platform (Windows / macOS / Linux) without requiring PTC Creo.
 * For the full 164-tool Pro edition (live PTC Creo bridge, LAMMPS DEM, nonlinear FEA,
 * Class-A surfacing audit & Live 3D Studio), see bin/creo9-mcp.exe and README.md.
 */

import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import path from "node:path";
import readline from "node:readline";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, "..");
const KERNEL_PY = path.join(__dirname, "core_kernel.py");

const SERVER_INFO = { name: "creo-mcp-core", version: "10.0.0-core" };

function resolvePython() {
  if (process.env.CREO9_CAD_PYTHON && existsSync(process.env.CREO9_CAD_PYTHON)) {
    return process.env.CREO9_CAD_PYTHON;
  }
  const winVenv = path.join(ROOT_DIR, ".venv_cad", "Scripts", "python.exe");
  if (existsSync(winVenv)) return winVenv;
  const unixVenv = path.join(ROOT_DIR, ".venv_cad", "bin", "python");
  if (existsSync(unixVenv)) return unixVenv;
  return process.platform === "win32" ? "python" : "python3";
}

function runCoreKernel(action, params = {}, timeoutMs = 180000) {
  const py = resolvePython();
  const run = spawnSync(py, [KERNEL_PY], {
    input: JSON.stringify({ action, params }),
    encoding: "utf8",
    env: { ...process.env, PYTHONUTF8: "1", PYTHONIOENCODING: "utf-8" },
    timeout: timeoutMs,
    maxBuffer: 24 * 1024 * 1024,
    windowsHide: true,
  });
  if (run.error) {
    return { ok: false, error: `Python spawn error (${py}): ${run.error.message}` };
  }
  const lines = (run.stdout || "")
    .trim()
    .split(/\r?\n/)
    .filter((l) => l.trim().startsWith("{"));
  const last = lines.pop();
  if (!last) {
    return {
      ok: false,
      error: `core_kernel returned no JSON (exit ${run.status}): ${(run.stderr || run.stdout || "").slice(0, 600)}`,
    };
  }
  try {
    return JSON.parse(last);
  } catch (err) {
    return { ok: false, error: `Invalid JSON from core_kernel: ${err.message}` };
  }
}

const TOOLS = [
  {
    name: "creo_core_capabilities",
    description:
      "Inspect Open-Core environment: Python runtime, CadQuery/OpenCASCADE, Gmsh, CalculiX (ccx), Matplotlib, and whether Pro v10 binaries are present.",
    inputSchema: { type: "object", properties: {} },
  },
  {
    name: "creo_core_cadquery_build",
    description:
      "Build a parametric 3D B-Rep solid using CadQuery/OpenCASCADE Python code (assign final shape to `result`) and export STEP + STL.",
    inputSchema: {
      type: "object",
      required: ["name", "code", "output_dir"],
      properties: {
        name: { type: "string", description: "Base output filename (no extension)" },
        code: { type: "string", description: "CadQuery script assigning final solid/Workplane to `result`" },
        output_dir: { type: "string", description: "Directory to write .step and .stl files" },
        stl_tolerance: { type: "number", default: 0.05 },
      },
    },
  },
  {
    name: "creo_core_step_inspect",
    description:
      "Inspect an existing STEP file via OpenCASCADE: bounding box (mm), exact volume (mm^3), surface area (mm^2), mass estimate (g), solid/face/edge counts.",
    inputSchema: {
      type: "object",
      required: ["step_path"],
      properties: {
        step_path: { type: "string", description: "Path to .step / .stp file" },
        density_g_cm3: { type: "number", default: 2.7, description: "Material density in g/cm^3 (default 2.70 for 6061-T6)" },
      },
    },
  },
  {
    name: "creo_core_interference_check",
    description:
      "Run exact OpenCASCADE 3D B-Rep boolean intersection check across multiple STEP files to detect real solid-to-solid interferences (volume in mm^3).",
    inputSchema: {
      type: "object",
      required: ["step_paths"],
      properties: {
        step_paths: {
          type: "array",
          items: { type: "string" },
          minItems: 2,
          description: "List of STEP file paths to test pairwise for 3D boolean overlap",
        },
        tolerance_mm3: { type: "number", default: 0.01, description: "Minimum overlap volume (mm^3) to flag as interference" },
      },
    },
  },
  {
    name: "creo_core_fea_static",
    description:
      "Run real 3D linear static finite-element analysis on a STEP solid using Gmsh (C3D10/C3D4 mesh) + CalculiX (ccx): fixes -Z (or selected) face and loads opposite face.",
    inputSchema: {
      type: "object",
      required: ["step_path", "force_n"],
      properties: {
        step_path: { type: "string", description: "Path to single-solid STEP file" },
        force_n: { type: "number", description: "Applied total force magnitude in Newtons (N)" },
        fix_side: { type: "string", enum: ["-Z", "+Z", "-X", "+X", "-Y", "+Y"], default: "-Z" },
        load_side: { type: "string", enum: ["+Z", "-Z", "+X", "-X", "+Y", "-Y"], default: "+Z" },
        load_axis: { type: "string", enum: ["X", "Y", "Z", "-X", "-Y", "-Z"], default: "-Z" },
        youngs_mpa: { type: "number", default: 68900, description: "Young's modulus MPa (6061-T6=68900, Steel=205000)" },
        poisson: { type: "number", default: 0.33 },
        yield_mpa: { type: "number", default: 240, description: "Material yield stress MPa (6061-T6=240)" },
        mesh_size_mm: { type: "number", default: 4.0 },
      },
    },
  },
  {
    name: "creo_core_render_4view",
    description:
      "Render a clean 2x2 four-view PNG preview (Iso, Front, Side, Top) directly from any STEP or STL file.",
    inputSchema: {
      type: "object",
      required: ["input_path", "output_png"],
      properties: {
        input_path: { type: "string", description: "Path to .step / .stp / .stl file" },
        output_png: { type: "string", description: "Path to output PNG file" },
        title: { type: "string", default: "Creo-MCP Open-Core 4-View" },
      },
    },
  },
];

function handleRequest(req) {
  const { id, method, params } = req;
  if (method === "initialize") {
    return {
      jsonrpc: "2.0",
      id,
      result: {
        protocolVersion: params?.protocolVersion || "2024-11-05",
        capabilities: { tools: {} },
        serverInfo: SERVER_INFO,
      },
    };
  }
  if (method === "notifications/initialized") {
    return null;
  }
  if (method === "tools/list") {
    return { jsonrpc: "2.0", id, result: { tools: TOOLS } };
  }
  if (method === "tools/call") {
    const name = params?.name;
    const args = params?.arguments || {};
    if (name === "creo_core_cadquery_build" && process.env.CREO9_DISABLE_PYTHON_EXEC === "1") {
      return {
        jsonrpc: "2.0",
        id,
        result: {
          content: [{ type: "text", text: JSON.stringify({ ok: false, error: "Disabled by CREO9_DISABLE_PYTHON_EXEC=1" }) }],
          isError: true,
        },
      };
    }
    const valid = new Set(TOOLS.map((t) => t.name));
    if (!valid.has(name)) {
      return {
        jsonrpc: "2.0",
        id,
        error: { code: -32601, message: `Unknown Open-Core tool: ${name}` },
      };
    }
    const out = runCoreKernel(name, args);
    return {
      jsonrpc: "2.0",
      id,
      result: {
        content: [{ type: "text", text: JSON.stringify(out, null, 2) }],
        isError: !out.ok,
      },
    };
  }
  return {
    jsonrpc: "2.0",
    id,
    error: { code: -32601, message: `Method not found: ${method}` },
  };
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on("line", (line) => {
  const trimmed = line.trim();
  if (!trimmed) return;
  let req;
  try {
    req = JSON.parse(trimmed);
  } catch {
    return;
  }
  const resp = handleRequest(req);
  if (resp && resp.id !== undefined) {
    process.stdout.write(JSON.stringify(resp) + "\n");
  }
});
