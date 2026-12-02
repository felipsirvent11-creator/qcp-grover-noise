# ---------- L3: topologies and compilation ----------
import time

from qiskit import QuantumCircuit
from qiskit.transpiler import CouplingMap
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import fake_provider

from .config import SEED, FAKE_BACKEND_NAME

__all__ = ["TOPOLOGIES", "BASIS_GATES", "get_fake_backend", "get_coupling_map",
           "count_2q_gates", "compile_circuit"]

TOPOLOGIES = ["all2all", "line", "grid", "heavyhex", "fake_backend"]
BASIS_GATES = ["cz", "rz", "sx", "x"]          # Heron-like native gates for the abstract topologies


def get_fake_backend(name: str = FAKE_BACKEND_NAME):
    """Return the fake IBM backend (calibration snapshot) called `name` from qiskit_ibm_runtime.fake_provider."""
    raise NotImplementedError


def get_coupling_map(topology: str, n_qubits: int) -> CouplingMap:
    """Coupling map with at least n_qubits for 'all2all', 'line', 'grid' or 'heavyhex'
    (CouplingMap.from_full / from_line / from_grid / from_heavy_hex)."""
    raise NotImplementedError


def count_2q_gates(qc: QuantumCircuit) -> int:
    """Number of two-qubit gates in a circuit (any gate acting on 2 qubits: cz, cx, ecr, ...)."""
    raise NotImplementedError


def compile_circuit(qc: QuantumCircuit, topology: str, opt_level: int = 1, seed: int = SEED):
    """Transpile qc for the given topology with generate_preset_pass_manager.

    Returns (compiled circuit, metrics), with metrics = {'n2q', 'depth', 'n_qubits_used', 'compile_time', 'layout'}.
    """
    raise NotImplementedError
