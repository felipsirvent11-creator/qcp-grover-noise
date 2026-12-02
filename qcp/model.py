# ---------- L2: analytic model ----------
import numpy as np
from scipy.optimize import curve_fit

try:
    import qutip as qt
    HAS_QUTIP = True
except ImportError:
    HAS_QUTIP = False

__all__ = ["HAS_QUTIP", "grover_theta", "p_ideal", "k_ideal", "p_noisy_model", "k_star_model",
           "expected_queries", "fit_eps", "p_ideal_qutip"]


def grover_theta(n: int, M: int) -> float:
    """Grover angle θ, with sin θ = sqrt(M/N) (L1.2)."""
    raise NotImplementedError


def p_ideal(n: int, M: int, k):
    """Ideal success probability sin²((2k+1)θ); k can be an int or a numpy array (L2.1)."""
    raise NotImplementedError


def k_ideal(n: int, M: int) -> int:
    """Ideal optimal number of iterations, round(π/(4θ) - 1/2) (L1.3)."""
    raise NotImplementedError


def p_noisy_model(k, n: int, M: int, eps: float, G0: float, G_it: float):
    """Noisy success probability F·P + (1-F)·M/N with F = exp(-eps·(G0 + k·G_it)) (L2.2)."""
    raise NotImplementedError


def k_star_model(n: int, M: int, eps: float, G0: float, G_it: float, k_max: int = None):
    """Integer k that maximises p_noisy_model (searching k = 0..k_max). Returns (k_star, P_max) (L2.3)."""
    raise NotImplementedError


def expected_queries(k, P):
    """Average number of oracle calls until success, Q(k) = (k+1)/P (L2.4)."""
    raise NotImplementedError


def fit_eps(k_values, P_values, n: int, M: int, G0: float, G_it: float):
    """Fit the effective error eps of p_noisy_model to measured P(k) with scipy curve_fit. Returns (eps, eps_error)."""
    raise NotImplementedError


def p_ideal_qutip(n: int, marked: list, k: int) -> float:
    """Independent check with QuTiP: build O and D as N×N matrices (Qobj), apply (D·O)^k to |s>
    and return the probability of the marked states. Used in E1 to cross-check Qiskit."""
    raise NotImplementedError
