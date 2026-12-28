<div align="center">

# Creo-MCP v10.0.0

### AI-First CAD + Real Multi-Physics CAE / FEA / DEM MCP Server (`Open-Core` + `164` Pro Tools)

**基础开源（Apache-2.0，30 秒离线上手） · 高级闭源（Pro v10.0.0 预编译全栈 164 工具）**
**让 Codex / Claude Code / Cursor / Antigravity 直接驱动 OpenCASCADE、CalculiX 真三维有限元、Sandia LAMMPS 颗粒破碎仿真与 PTC Creo**

[![Version](https://img.shields.io/badge/version-v10.0.0-0ea5e9?style=for-the-badge)](https://github.com/chujiangweiyuli/Creo-MCP)
[![Open-Core](https://img.shields.io/badge/Core-Apache--2.0_Open_Source-10b981?style=for-the-badge)](#open-core-架构基础开源--高级闭源)
[![Pro Tools](https://img.shields.io/badge/Pro_v10-164_MCP_Tools-6366f1?style=for-the-badge)](AGENTS.md)
[![Solvers](https://img.shields.io/badge/Real_Solvers-CalculiX_·_LAMMPS_·_Gmsh_·_MuJoCo-f59e0b?style=for-the-badge)](docs/SOLVER_BENCHMARKS.md)

[Open-Core 对比](#open-core-架构基础开源--高级闭源) · [30 秒上手开源基础版](#方案一30-秒上手开源基础版无需-creo源码全透明) · [部署 Pro v10 完整版](#方案二部署-pro-v1000-预编译完整版164-工具) · [AI Agent 协议 (`AGENTS.md`)](AGENTS.md)

</div>

---

## 首屏实测成果（全部为公开基准算例 · 真求解器直接生成）

> 坚持 **`STRICT_REAL_SOLVE = True`**——所有模型、工程蓝图、应力云图与颗粒破碎轨迹均由 OpenCASCADE、PTC Creo、Gmsh 5.0 + CalculiX 2.22 与 Sandia LAMMPS 真实计算生成，绝不编造假物理数据。

| 原生 PTC Creo 9 39 件模块装配四视图（公开基准） | 真实 CalculiX 2.22 动刀 `120 N·m` 有限元应力云图 |
|---|---|
| ![Creo 9 Full Assembly 4-View](showcase/G8_120_Creo9_Full_4View.jpg) | ![CalculiX Rotor Knife FEA](showcase/G8_FEA_RotorKnife_120Nm.png) |

| 真实 Sandia LAMMPS 三维聚合物破碎 DEM（扭矩 + 碎片分布） | 真实 CalculiX 2.22 非线性弹塑性 FEA + 自动网格收敛 |
|---|---|
| ![LAMMPS BPM Fracture DEM](showcase/01_lammps_bpm_pla_fracture.png) | ![CalculiX Elastoplastic FEA](showcase/04_fea_nonlinear_elastoplastic.png) |

---

## Open-Core 架构（基础开源 + 高级闭源）

为了让所有开发者既能 **放心审计源码、30 秒零门槛上手**，又能体验 **工业级 164 工具全栈闭环**，本仓库采用清晰的 **Open-Core 双层结构**：

| 维度 | 🟢 Open-Core 开源基础版 (`core/`) | 🔵 Pro v10.0.0 闭源增强版 (`bin/` + `server/*.pyd`) |
|---|---|---|
| **代码形态** | **100% 开源源码**（Apache-2.0，可直接审查 `core/index.mjs` 与 `core/core_kernel.py`） | 预编译原生二进制（Node SEA `bin/creo9-mcp.exe` + 10 个 Cython/MSVC x64 `.pyd`） |
| **运行平台** | Windows / macOS / Linux（**无需安装 Creo**） | Windows x64 + Python 3.12（离线可独立跑，配本地桥接器可实时联控 Creo） |
| **核心能力** | 6 个基础工具：参数化 CadQuery B-Rep 造模（STEP/STL）、STEP 体积/质量/包围盒质检、多零件 B-Rep 布尔干涉检查、基础 Gmsh+CalculiX 线弹性静力 FEA、4 视图出图、环境自检 | **164 个全栈工具**：原生 PTC Creo 双向实时联控与前台共享视口、v10 实时三维直播与装配动画、非线性弹塑性/瞬态冲击/热/模态/接触/疲劳 FEA、Sandia LAMMPS 破碎与振动筛分 DEM、3D 通行孔隙防卡料校验、转子临界转速 Campbell 图、A 级曲面斑马纹/G2 审计、公差链分析、帕累托多目标优化与制造成本估算 |

---

## 方案一：30 秒上手开源基础版（无需 Creo，源码全透明）

适合所有想先审代码、立刻体验 **AI 参数化三维建模 + B-Rep 干涉检测 + 真三维静力有限元** 的开发者（支持 Windows / macOS / Linux，需要 Node.js >= 20 与 Python >= 3.10）：

```bash
git clone https://github.com/chujiangweiyuli/Creo-MCP.git
cd Creo-MCP

# 安装开源基础版 Python 依赖
python -m venv .venv_cad
.venv_cad/Scripts/pip install cadquery scipy numpy gmsh matplotlib   # macOS/Linux 用 .venv_cad/bin/pip
```

在 Codex / Claude Code / Cursor / Antigravity 中注册开源基础版：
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
全部 6 个基础工具源码公开在 [`core/index.mjs`](core/index.mjs) 与 [`core/core_kernel.py`](core/core_kernel.py)，零外部 npm 依赖、零黑盒。

---

## 方案二：部署 Pro v10.0.0 预编译完整版（164 工具 · Windows x64 / Python 3.12）

> **环境说明**：本仓库仅检测本机 `CREO_DIR` 路径、Python 3.12 环境与可选求解器，**不做任何授权校验或拦截**，直接对接本机可正常运行的 Creo 安装目录。第三方 PTC SDK 文件不包含在本仓库中（见 [`native/README.md`](native/README.md)）。

### 第 1 步：拉取仓库并解压 Pro 可执行程序
```powershell
git clone https://github.com/chujiangweiyuli/Creo-MCP.git
cd Creo-MCP
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
```
脚本会自动把 `bin/creo9-mcp-win64.zip` 解压为 `bin/creo9-mcp.exe`、校验 SHA-256，并自动识别本机 Creo 路径、打印可直接复制的 MCP 配置。

### 第 2 步：创建 Python 3.12 虚拟环境并安装依赖（务必使用 Python 3.12）
> `server/*.cp312-win_amd64.pyd` 为 Python 3.12 原生编译模块，若本机装有多个 Python 版本，请明确用 `py -3.12`：

```powershell
py -3.12 -m venv .venv_cad
.venv_cad\Scripts\python -m pip install -U pip
.venv_cad\Scripts\pip install cadquery scipy numpy gmsh mujoco trimesh networkx matplotlib imageio imageio-ffmpeg ezdxf pyvista vtk
```

### 第 3 步：放入本地 Creo 桥接器（可选，仅实时操控本地 Creo 时需要）
将对应 Creo 版本的本地桥接程序放到仓库根目录的 `native/` 下（`native/creo9_bridge_daemon.exe`，以及可选的 `native/creo9_bridge.dll`）。即使暂未放入桥接器，所有离线 OpenCASCADE / CadQuery / 有限元 / DEM / 实时三维可视化工具也可直接运行。

### 第 4 步：一键自检环境
```powershell
.venv_cad\Scripts\python scripts\creo9_mcp_doctor.py
```

### 第 5 步：将 `bin/creo9-mcp.exe` 注册到 AI 客户端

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
- `CREO9_READ_ONLY=1` — 禁用写操作工具
- `CREO9_DISABLE_PYTHON_EXEC=1` — 禁用 `creo_cadquery_build` 脚本执行
- `CREO9_DISABLE_MAPKEY=1` — 禁用 `creo_run_mapkey`
- `CREO9_ALLOWED_ROOTS=C:\Work\ProjectA;D:\CAD` — 限制文件读写根目录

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
