# Pytest L4 Software Testing Pipeline

Production-grade **Level 0 – Level 4** multi-layer QA and verification harness for `/Users/ramrupsatpati/Desktop/Python`.

## Test Maturity Layers

| Level | Scope | What It Guarantees |
| :--- | :--- | :--- |
| **L0** | Static & Artifact Integrity | Every `.py` file compiles cleanly via AST, zero Git conflict markers, no leaked private keys, valid JSON/YAML configs, loadable C++ `libsurfer_engine.dylib`, valid Blender assets & multi-page IEEE PDF. |
| **L1** | Deterministic Unit Tests | Isolated core logic checks across 2048, Chess Engine, Modern Chess, Chudnovsky Pi, Tetris, Minesweeper, Kapman, Bubble Blast, AB Causal Lab, and Econometric Preprocessor. |
| **L2** | Integration & FFI Contracts | End-to-end C++ `ctypes` ABI + SaveManager round-trip, DGP → OLS vs Cluster-Robust SE statistical consistency, Chess Board → Eval → Minmax search, and Preprocessor → Rolling-Origin Backtester. |
| **L3** | Property-Based & Fuzzing | Hypothesis mathematical invariant proofs (2048, Chudnovsky Pi, Minesweeper) and 3,000-tick randomized action fuzzing against the C++ Subway Surfers engine (zero NaN/Inf/OOB/crash). |
| **L4** | Performance SLAs, Soak & Native Gates | Hard latency budgets from `quality_gates.yaml`, `tracemalloc` memory leak guards, strict determinism, and subprocess orchestration of native project test suites. |

## Quick Start

```bash
cd /Users/ramrupsatpati/Desktop/Python/pytest_pipeline

# Run the complete L0 -> L4 pipeline with HTML dashboard + JUnit XML
./run_pipeline.sh

# Run a single level
./run_pipeline.sh --level L0
./run_pipeline.sh --level L4

# Run cumulatively up to L2
./run_pipeline.sh --up-to L2

# Filter by project
./run_pipeline.sh --project subway
./run_pipeline.sh --project chudnovsky

# Parallel execution (pytest-xdist)
./run_pipeline.sh --parallel
```

## Outputs
- `reports/l4_dashboard.html` — Self-contained interactive executive HTML Quality Gate Dashboard
- `reports/l4_report.json` — Machine-readable telemetry & SLA measurements
- `reports/junit.xml` — CI/CD-compatible JUnit XML test report
