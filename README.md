<div align="center">

# Creo-MCP v10.0.0

### AI-First CAD + Real Multi-Physics CAE / FEA / DEM MCP Server (`164` Tools)

**把 PTC Creo 与真三维多物理场仿真引擎直接接进 Codex / Claude Code / Cursor / Antigravity**
**一句话完成参数化建模、复杂多件装配、动态干涉检查、CalculiX 真三维有限元、Sandia LAMMPS 破碎仿真与自动工程出图！**

[![Version](https://img.shields.io/badge/version-v10.0.0-0ea5e9?style=for-the-badge)](https://github.com/chujiangweiyuli/Creo-MCP)
[![MCP Tools](https://img.shields.io/badge/MCP_Tools-164_Industrial_Tools-10b981?style=for-the-badge)](AGENTS.md)
[![Runtime](https://img.shields.io/badge/Ready_to_Run-Windows_x64_Precompiled-6366f1?style=for-the-badge)](#快速部署指南windows-x64--python-312)
[![Solvers](https://img.shields.io/badge/Real_Solvers-CalculiX_·_LAMMPS_·_Gmsh_·_MuJoCo-f59e0b?style=for-the-badge)](docs/SOLVER_BENCHMARKS.md)

[快速部署 (164 工具完整版)](#快速部署指南windows-x64--python-312) · [跨平台轻量版 (`core/`)](#跨平台轻量版无需-creo30-秒体验) · [AI Agent 协议 (`AGENTS.md`)](AGENTS.md) · [更多真求解器实测案例](#更多公开基准算例与真求解器展示)

</div>

---

## 首屏实测成果（AI 一句话驱动真求解器直接生成）

> 坚持 **`STRICT_REAL_SOLVE = True`**——所有模型、工程蓝图、应力云图与颗粒破碎轨迹均由 OpenCASCADE、PTC Creo、Gmsh 5.0 + CalculiX 2.22 与 Sandia LAMMPS 真实计算生成，绝不编造假物理数据。

| 原生 PTC Creo 9 39 件模块装配四视图 | 真实 CalculiX 2.22 动刀 `120 N·m` 有限元应力云图 |
|---|---|
| ![Creo 9 Full Assembly 4-View](showcase/G8_120_Creo9_Full_4View.jpg) | ![CalculiX Rotor Knife FEA](showcase/G8_FEA_RotorKnife_120Nm.png) |

| 真实 Sandia LAMMPS 三维聚合物破碎 DEM（扭矩 + 碎片分布） | 真实 CalculiX 2.22 非线性弹塑性 FEA + 自动网格收敛 |
|---|---|
| ![LAMMPS BPM Fracture DEM](showcase/01_lammps_bpm_pla_fracture.png) | ![CalculiX Elastoplastic FEA](showcase/04_fea_nonlinear_elastoplastic.png) |

---

## 核心亮点：一台 AI 驱动的全栈机械工程工作站（`164` 工具）

| 核心模块 | 代表能力与真求解器 |
|---|---|
| **PTC Creo 原生联控** | 骨架建模、参数化草图拉伸/切除、关系式与族表、机构运动副、自动多件装配、动态干涉校验、前台共享视口 (`127.0.0.1:29091`) 与 1080p MP4 动画录制 |
| **真三维有限元 (Gmsh + CalculiX 2.22)** | 线弹性静力、非线性弹塑性 (`*PLASTIC + *NLGEOM`)、瞬态冲击、离心载荷、模态/转子临界转速 Campbell 图、热分析、接触预紧、疲劳与自动网格收敛 |
| **真三维离散元 (Sandia LAMMPS)** | 聚合物粘结颗粒破碎 DEM（实时输出切削扭矩曲线 `Torque(t)` 与碎片分布 `d50/d90`）、双层振动筛分与堵料/漏筛分析 |
| **实时 3D 工作室 & 工程审计 (`v10`)** | 实时三维建模与装配动画直播、3D EDT 通行孔隙防卡料验证（专抓“0 干涉但卡料”隐患）、A 级曲面斑马纹与 G2 连续性审计、公差链分析、帕累托多目标优化与 B-Rep 制造成本估算 |
| **双形态极速上手** | **Windows x64 完整版（164 工具）**已预编译为单文件可执行程序，免装复杂编译环境开箱即用；同时内置 **跨平台轻量版（`core/`）**，Windows / macOS / Linux 无需 Creo 30 秒直接跑通建模、干涉与有限元！ |

---

## 快速部署指南（Windows x64 / Python 3.12 · 164 工具完整版）

> **环境说明**：直接对接本机可正常运行的 Creo 安装目录（自动识别 `CREO_DIR`），不挑版本环境；所有离线 OpenCASCADE / 有限元 / 破碎仿真 / 实时三维可视化工具在未打开 Creo 时也可直接运行。

### 第 1 步：拉取仓库并一键初始化
```powershell
git clone https://github.com/chujiangweiyuli/Creo-MCP.git
cd Creo-MCP
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
```
脚本会自动解压 `bin/creo9-mcp.exe`、校验完整性，并自动识别本机 Creo 路径、打印可直接复制的客户端配置。

### 第 2 步：创建 Python 3.12 虚拟环境并安装依赖（务必使用 Python 3.12）
```powershell
py -3.12 -m venv .venv_cad
.venv_cad\Scripts\python -m pip install -U pip
.venv_cad\Scripts\pip install cadquery scipy numpy gmsh mujoco trimesh networkx matplotlib imageio imageio-ffmpeg ezdxf pyvista vtk
```

### 第 3 步：配置本地 Creo 桥接并一键自检
将本地 Creo 桥接程序放入 `native/`（说明见 [`native/README.md`](native/README.md)），运行自检：
```powershell
.venv_cad\Scripts\python scripts\creo9_mcp_doctor.py
```

### 第 4 步：注册到你的 AI 客户端

#### Codex (`~/.codex/config.toml`)
```toml
[mcp_servers.creo9]
command = "C:/path/to/Creo-MCP/bin/creo9-mcp.exe"
env = { CREO_DIR = "D:/PTC/Creo 9.0.0.0" }
```

#### Claude Code / Cursor / Antigravity (`mcp_config.json`)
```json
{
  "mcpServers": {
    "creo9-mcp": {
      "command": "C:/path/to/Creo-MCP/bin/creo9-mcp.exe",
      "env": {
        "CREO_DIR": "D:/PTC/Creo 9.0.0.0",
        "CREO9_CONNECT_MODE": "GUI"
      }
    }
  }
}
```

### 可选安全开关（Security Guards）
- `CREO9_READ_ONLY=1` — 仅允许只读查询与分析
- `CREO9_DISABLE_PYTHON_EXEC=1` — 禁用脚本执行工具
- `CREO9_DISABLE_MAPKEY=1` — 禁用 Mapkey 执行
- `CREO9_ALLOWED_ROOTS=C:\Work\ProjectA;D:\CAD` — 限制文件读写目录

---

## 跨平台轻量版（无需 Creo，30 秒体验）

支持 Windows / macOS / Linux（Node.js >= 20 + Python >= 3.10），内置 6 个开箱即用核心工具（CadQuery 参数化造模、STEP 几何质检、多零件 B-Rep 干涉检测、Gmsh+CalculiX 静力有限元、四视图渲染），源码位于 [`core/`](core/)：

```bash
python -m venv .venv_cad
.venv_cad/Scripts/pip install cadquery scipy numpy gmsh matplotlib   # macOS/Linux 用 .venv_cad/bin/pip
```

```json
{
  "mcpServers": {
    "creo-mcp-core": {
      "command": "node",
      "args": ["C:/path/to/Creo-MCP/core/index.mjs"]
    }
  }
}
```

---

## 更多公开基准算例与真求解器展示

### 1. 原生 Creo 9 内部三排错位刀辊剖切 & 自动工程蓝图
| 内部三排错位刀辊剖切 | 自动工程蓝图输出 |
|---|---|
| ![Creo 9 Core Cutaway](showcase/G8_120_Creo9_CoreCutaway_4View.jpg) | ![Engineering Blueprint](showcase/G8_120_Engineering_Blueprint.png) |

### 2. LAMMPS GRANULAR 双层振动筛分 & 3D 通行孔隙防卡料验证
| LAMMPS GRANULAR 双层振动筛分（`4/3 mm`, `18.9°`） | 负样本拦截：`2 mm` 槽口卡死 `4 mm` 颗粒 (`FAIL`) |
|---|---|
| ![LAMMPS GRANULAR Sieving](showcase/02_lammps_dm5_particle_flow.png) | ![Functional Validation FAIL](showcase/03_functional_validation_dm5_fail.png) |

| 修复复验：`6 mm` 槽口通畅通过 (`PASS`) | CalculiX `*FREQUENCY` Campbell 图 + ISO 1940-1 动平衡 |
|---|---|
| ![Functional Validation PASS](showcase/03b_functional_validation_fixed_pass.png) | ![Rotor Dynamics Campbell](showcase/05_rotor_campbell_balance.png) |

### 3. 多目标帕累托设计优化（重量 / 应力 / 成本协同寻优）
![Multi-Objective Pareto Design Optimizer](showcase/06_pareto_design_optimizer.png)

---

## 文档索引
- [`core/index.mjs`](core/index.mjs) · [`core/core_kernel.py`](core/core_kernel.py) — Apache-2.0 开源基础版源码
- [`AGENTS.md`](AGENTS.md) — AI Agent 操作协议与 Pro 164 工具路由表
- [`native/README.md`](native/README.md) — 本地 Creo 桥接器放置说明
- [`docs/SOLVER_BENCHMARKS.md`](docs/SOLVER_BENCHMARKS.md) — 求解器收敛标准与工程审计门禁
- [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md) — 第三方组件与分发边界说明
- [`LICENSE`](LICENSE) — Apache-2.0（适用于 `core/` 开源基础版与公开脚本）
