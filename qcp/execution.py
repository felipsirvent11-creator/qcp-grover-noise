# ---------- L5: execution ----------
from datetime import datetime, timezone

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, DensityMatrix
from qiskit_aer import AerSimulator
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler, Batch

from . import config
from .config import SEED, SHOTS_SIM, SHOTS_HW

__all__ = ["run_exact", "run_shots", "get_service", "run_hardware", "calibration_snapshot"]


def run_exact(qc: QuantumCircuit, noise=None) -> dict:
    """Exact probabilities {bitstring: p} of the data qubits (Statevector if noise is None, density matrix otherwise)."""
    raise NotImplementedError


def run_shots(qc: QuantumCircuit, noise=None, shots: int = SHOTS_SIM, seed: int = SEED) -> dict:
    """Simulate with AerSimulator and return the counts {bitstring: count}."""
    raise NotImplementedError


def get_service() -> QiskitRuntimeService:
    """Load the IBM account saved on this computer (no token in the notebook)."""
    raise NotImplementedError


def run_hardware(circuits: list, backend_name: str, shots: int = SHOTS_HW,
                 dynamical_decoupling: bool = False, twirling: bool = False) -> list:
    """Send compiled circuits to IBM hardware with SamplerV2 inside a Batch (only if RUN_HARDWARE).

    DD and twirling are switched on through sampler.options (L6).
    Returns one dict per circuit: {'counts', 'job_id', 'backend', 'date', 'layout', 'shots'}.
    Must check `config.RUN_HARDWARE` at call time and refuse to run otherwise.
    """
    raise NotImplementedError


def calibration_snapshot(backend, qubits: list) -> dict:
    """T1, T2, gate errors and readout errors of the qubits used, read from the backend at run time."""
    raise NotImplementedError
