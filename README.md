# Grover under noise — QC&P final project

Final project for *Quantum Computing and Programming* (Master in Quantum Information, 2026–27):
how topology, MCZ decomposition and error mitigation shift the optimal number of Grover
iterations $k^\ast$ and the maximum success probability $P_\max$, from noiseless simulation
to real IBM hardware.

- **Report:** 8 January · **Defence:** 11 January

## Layout

| Path | Content |
|---|---|
| `QCP_project.ipynb` | The deliverable: theory, experiments E1–E7, synthesis, references |
| `qcp/` | Part I functions (L1–L8), imported by the notebook |
| `CLAUDE.md` | Detailed guide: function contracts, pitfalls, implementation order |
| `tools/` | Git helper scripts |
| `results/`, `figures/` | Generated CSVs and PDFs |

| Module | Block |
|---|---|
| `qcp/config.py` | Shared constants and run-time flags |
| `qcp/circuits.py` | L1 MCZ gate and Grover circuits |
| `qcp/model.py` | L2 analytic noise model |
| `qcp/compilation.py` | L3 topologies and compilation |
| `qcp/noise.py` | L4 noise models |
| `qcp/execution.py` | L5 execution (exact, shots, hardware) |
| `qcp/mitigation.py` | L6 suppression and mitigation |
| `qcp/metrics.py` | L7 metrics |
| `qcp/storage.py` | L8 saving and plotting |

## Setup (once per computer)

```powershell
git clone <repo-url>
cd <repo-folder>
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python tools/setup_git.py
```

`tools/setup_git.py` activates a git filter that strips notebook outputs on commit, so
only code and text are versioned (your local notebook keeps its outputs).

Launch Jupyter **from the repository root** so that `import qcp` works.

## Working in parallel

- Library code goes in `qcp/*.py`. Each author owns different modules, so git merges
  cleanly. The notebook reloads them automatically (`%autoreload 2`).
- Experiment cells (E1–E7) are still in the notebook: agree who edits which experiment
  before touching it, and commit/pull often.
- Workflow: `git pull` → work → `git add` / `git commit` → `git pull` → `git push`.
- If you change a function signature, a column of the results schema or a constant in
  `qcp/config.py`, tell the other author.

## Rules

- Never write the IBM token in any file. Save it once with
  `QiskitRuntimeService.save_account(...)`.
- `RUN_HARDWARE = False` by default: hardware runs use the Open Plan quota (≈10 min / 28 days).
- Notebook text in British English.
