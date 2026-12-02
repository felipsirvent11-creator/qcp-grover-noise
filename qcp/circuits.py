# ---------- L1: MCZ gate and Grover circuits ----------
from qiskit import QuantumCircuit
from qiskit.circuit.library import MCXGate

from .config import SEED

# MCX decompositions used for the MCZ (see L1.5). Imported separately so that a
# missing function does not leave the other one undefined.
try:
    from qiskit.synthesis import synth_mcx_n_clean_m15   # V-chain with clean ancillas
except ImportError:
    synth_mcx_n_clean_m15 = None
    print("Warning: this Qiskit version lacks synth_mcx_n_clean_m15 ('vchain').")
try:
    from qiskit.synthesis import synth_mcx_noaux_sp22    # linear depth, no ancillas
except ImportError:
    synth_mcx_noaux_sp22 = None
    print("Warning: this Qiskit version lacks synth_mcx_noaux_sp22 ('linear').")

__all__ = ["MCZ_METHODS", "mcz_gate", "choose_marked", "oracle", "diffuser", "grover_circuit"]

MCZ_METHODS = ["noancilla", "vchain", "linear"]   # options compared in E2 (see L1.5)


def mcz_gate(n: int, method: str = "noancilla") -> QuantumCircuit:
    """Multi-controlled Z on n qubits (controls: qubits 0..n-2, target: qubit n-1).

    method: 'noancilla' (MCXGate), 'vchain' (synth_mcx_n_clean_m15 [9]) or 'linear' (synth_mcx_noaux_sp22 [10]).
    Returns a circuit with the n data qubits first and any ancillas after them.
    Built as H(target) · MCX · H(target) (L1.4).
    """
    raise NotImplementedError


def choose_marked(n: int, M: int, seed: int = SEED) -> list:
    """Choose M different marked bitstrings of length n (Qiskit order) in a reproducible way."""
    raise NotImplementedError


def oracle(n: int, marked: list, method: str = "noancilla") -> QuantumCircuit:
    """Phase oracle: flips the sign of each marked state using X gates + MCZ (L1.4)."""
    raise NotImplementedError


def diffuser(n: int, method: str = "noancilla") -> QuantumCircuit:
    """Diffuser H X MCZ X H: reflection about the uniform superposition (L1.2, L1.4)."""
    raise NotImplementedError


def grover_circuit(n: int, marked: list, k: int, method: str = "noancilla", measure: bool = True) -> QuantumCircuit:
    """Full Grover circuit: Hadamards on all data qubits, then k times (oracle + diffuser).

    If measure=True only the n data qubits are measured (not the ancillas).
    """
    raise NotImplementedError
