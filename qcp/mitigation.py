# ---------- L6: mitigation ----------
import numpy as np
from scipy.optimize import curve_fit

from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate, YGate
from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import ALAPScheduleAnalysis, PadDynamicalDecoupling

from .config import SHOTS_SIM

__all__ = ["MITIGATIONS", "add_dd", "fold_circuit", "readout_matrices", "correct_readout", "zne_extrapolate"]

MITIGATIONS = ["none", "readout", "dd", "zne", "dd+readout"]


def add_dd(qc_compiled: QuantumCircuit, backend) -> QuantumCircuit:
    """Insert XY4 dynamical decoupling in idle times (ALAPScheduleAnalysis + PadDynamicalDecoupling) (L6.1)."""
    raise NotImplementedError


def fold_circuit(qc_compiled: QuantumCircuit, factor: int) -> QuantumCircuit:
    """Noise amplification for ZNE: U -> U (U† U)^m with factor = 2m+1 (1, 3, 5), with barriers (L6.4)."""
    raise NotImplementedError


def readout_matrices(noise_or_backend, n_qubits: int, shots: int = SHOTS_SIM) -> list:
    """Measure one 2x2 readout matrix per qubit from the |0...0> and |1...1> calibration circuits (L6.3)."""
    raise NotImplementedError


def correct_readout(counts: dict, matrices: list) -> dict:
    """Readout correction: solve A_tot · p_true = p_measured, clip negatives and renormalise (L6.3)."""
    raise NotImplementedError


def zne_extrapolate(factors: list, values: list, method: str = "linear", floor: float = 0.0) -> float:
    """Extrapolate P to zero noise with a linear or exponential (floor + A·exp(-γc)) fit (L6.4)."""
    raise NotImplementedError
