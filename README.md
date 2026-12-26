# Grover under noise — QC&P final project

Final project for *Quantum Computing and Programming* (Master in Quantum Information and Photonics, 2026–27):
how topology, MCZ decomposition and error mitigation shift the optimal number of Grover
iterations $k^\ast$ and the maximum success probability $P_\max$, from noiseless simulation
to real IBM hardware.

- **Report:** 8 January · **Defence:** 11 January
- **Authors:** four (see the notebook title cell)

## Layout

| Path | Content |
|---|---|
| `QCP_project.ipynb` | The deliverable: theory and code (Part 1), experiments (Part 2), synthesis and references (Part 3) |
| `tools/` | Git helper scripts |
| `results/` | Generated CSVs, `hw_circuits.qpy` (the circuits sent to hardware) and `hardware_raw_*.json` |
| `figures/` | Generated PDFs |
| `poster/` | A3 poster in LaTeX (`poster.tex` + `figures/`): upload the folder to Overleaf and compile with pdfLaTeX |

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
| `USE_CACHE` | `True` | load `results/<experiment>.csv` if it exists. **Delete the CSV after changing an experiment** |
| `RUN_HARDWARE` | `False` | send jobs to IBM; only the authors switch it on |

Run all cells from top to bottom. With the tables already in `results/` this takes a few minutes; with `USE_CACHE = False` (or an empty `results/`) everything is recomputed, which takes about 20 minutes, mainly Sections 2.2 and 2.5.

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
4. Run Section 2.6 with `RUN_HARDWARE = True`: first `E6_STAGE = "pilot"` (done on 16 Dec 2026),
   then `"main"`. Budget: about 10 min of QPU time per 28 days. Records are saved in
   `results/hardware_raw_*.json`; copy them into `HARDWARE_DATA` (appendix) and commit the
   JSON file. Only one author runs the hardware cells; the others read the stored results.

## Working in parallel

- One notebook for four people merges badly: each author owns specific sections (1.1–1.9,
  2.1–2.7) and nobody edits someone else's cells without telling them.
- One branch per task and a Pull Request to `main`; `nbdime` (`nbdime config-git --enable`)
  shows notebook diffs cell by cell.
- Workflow: `git pull` → work → `git add` / `git commit` → `git pull` → `git push`.
- If you change a function signature, a column of the results schema or a constant of the
  settings cell, tell the others.

## Rules

- Never write the IBM token in any file.
- `RUN_HARDWARE = False` by default: hardware runs use the Open Plan quota.
- Notebook text in British English.
