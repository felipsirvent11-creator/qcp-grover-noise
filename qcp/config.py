"""Global constants and run-time flags shared by all qcp modules.

The notebook (Part 0, settings cell) sets RUN_HARDWARE and USE_CACHE here with
`config.RUN_HARDWARE = ...` so that the library functions see the same values.
Functions must read them as `config.X` at call time (not `from config import X`).
"""
from pathlib import Path

SEED = 1234                     # fixed seed for reproducibility

# Run-time flags (overwritten from the notebook)
RUN_HARDWARE = False            # True: send jobs to IBM (uses Open Plan QPU time)
USE_CACHE = True                # reuse saved results in results/ if they exist

# Folders for results (CSV) and figures (PDF), relative to the working directory
RESULTS_DIR = Path("results")
FIG_DIR = Path("figures")

# Statistics
SHOTS_SIM = 4000
SHOTS_HW = 4000

# Target IBM device (TODO: confirm which devices the Open Plan offers when we run)
TARGET_BACKEND = "ibm_fez"
FAKE_BACKEND_NAME = "FakeFez"   # snapshot of the same device in qiskit_ibm_runtime.fake_provider

# Open Plan budget: about 10 min of QPU time every 28 days
QPU_BUDGET_SECONDS = 600

# IBM credentials: never write the token in the code or the notebook.
# Save it once with QiskitRuntimeService.save_account(...) in a separate terminal.
