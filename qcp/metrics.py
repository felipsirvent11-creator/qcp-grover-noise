# ---------- L7: metrics ----------
import numpy as np

__all__ = ["success_prob", "binom_err", "k_opt_from_curve", "sso", "tvd", "marked_is_mode"]


def success_prob(counts_or_probs: dict, marked: list) -> float:
    """Probability of the marked states (works with counts or probabilities)."""
    raise NotImplementedError


def binom_err(P, shots: int):
    """Binomial standard error sqrt(P(1-P)/shots); 0 for exact simulations (shots = 0)."""
    raise NotImplementedError


def k_opt_from_curve(k_values, P_values) -> int:
    """k with the largest success probability."""
    raise NotImplementedError


def sso(p: dict, q: dict) -> float:
    """Squared statistical overlap (sum_x sqrt(p_x q_x))^2 between two distributions [4]."""
    raise NotImplementedError


def tvd(p: dict, q: dict) -> float:
    """Total variation distance 0.5 * sum_x |p_x - q_x|."""
    raise NotImplementedError


def marked_is_mode(probs: dict, marked: list, shots: int) -> bool:
    """True if a marked state is the most likely outcome with a margin larger than 3 sigma."""
    raise NotImplementedError
