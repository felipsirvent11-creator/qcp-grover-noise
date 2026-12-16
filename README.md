# Grover under noise — QC&P final project

Final project for *Quantum Computing and Programming* (Master in Quantum Information, 2026–27):
how topology, MCZ decomposition and error mitigation shift the optimal number of Grover
iterations $k^\ast$ and the maximum success probability $P_\max$, from noiseless simulation
to real IBM hardware.

- **Report:** 8 January · **Defence:** 11 January
- **Authors:** four (see the notebook title cell)

## Layout

| Path | Content |
|---|---|
| `QCP_project.ipynb` | The deliverable: all the code (Part I, L1–L8), experiments E1–E7, synthesis, references |
| `CLAUDE.md` | Detailed guide: function contracts, pitfalls, implementation order |
| `tools/` | Git helper scripts |
| `results/` | Generated CSVs, `hw_circuits.qpy` (the circuits sent to hardware) and `hardware_raw_*.json` |
| `figures/` | Generated PDFs |

All the code lives in the notebook: there are no separate `.py` modules.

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

Launch Jupyter **from the repository root**: the `results/` and `figures/` paths depend on it.

## Running the notebook

Settings are in the second code cell (Part 0):

| Flag | Default | Meaning |
|---|---|---|
| `SKELETON` | `True` | only define functions; set to `False` to run checks and experiments |
| `FAST_MODE` | `False` | small sizes for debugging (a full run takes much longer, mainly E2 and E5) |
| `USE_CACHE` | `True` | load `results/<experiment>.csv` if it exists. **Delete the CSV after changing an experiment** |
| `RUN_HARDWARE` | `False` | send jobs to IBM; only the authors switch it on |

Recommended: `SKELETON = False`, `FAST_MODE = True` to develop; then `FAST_MODE = False` for the final run.

## Real hardware (IBM Quantum Open Plan, free)

1. Create an account and an Open Plan instance at <https://quantum.cloud.ibm.com>.
2. Save the API key **once, in a separate terminal** (never in a file of this repository):
   ```python
   from qiskit_ibm_runtime import QiskitRuntimeService
   QiskitRuntimeService.save_account(channel="ibm_quantum_platform", token="...",
                                     instance="<instance CRN>", set_as_default=True)
   ```
3. Target device: `ibm_fez` (simulated by `FakeFez`). If it is not available, change
   `TARGET_BACKEND` and `FAKE_BACKEND_NAME` together (e.g. `ibm_kingston` / `FakeKingston`).
4. Run E6 with `RUN_HARDWARE = True`: first `E6_STAGE = "pilot"` (done on 16 Dec 2026),
   then `"main"`. Budget: about 10 min of QPU time per 28 days. Records are saved in
   `results/hardware_raw_*.json`; copy them into `HARDWARE_DATA` (appendix) and commit the
   JSON file. Only one author runs the hardware cells; the others read the stored results.

## Working in parallel

- One notebook for four people merges badly: each author owns specific blocks (L1–L8,
  E1–E7) and nobody edits someone else's cells without telling them.
- One branch per task and a Pull Request to `main`; `nbdime` (`nbdime config-git --enable`)
  shows notebook diffs cell by cell.
- Workflow: `git pull` → work → `git add` / `git commit` → `git pull` → `git push`.
- If you change a function signature, a column of the results schema or a constant of the
  settings cell, tell the others.

## Rules

- Never write the IBM token in any file.
- `RUN_HARDWARE = False` by default: hardware runs use the Open Plan quota.
- Notebook text in British English.
