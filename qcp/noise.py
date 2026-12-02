# ---------- L4: noise models ----------
from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError

from .compilation import BASIS_GATES, get_fake_backend

__all__ = ["NOISE_KINDS", "make_noise"]

NOISE_KINDS = ["ideal", "depol", "depol_readout", "calibrated"]


def make_noise(kind: str, eps: float = 0.0, p_readout: float = 0.0, thermal: bool = True):
    """Build an Aer NoiseModel.

    kind = 'ideal' -> None
           'depol' -> depolarizing_error(eps) on 2-qubit gates, eps/10 on 1-qubit gates (L4.1)
           'depol_readout' -> 'depol' + ReadoutError with probability p_readout (L4.3)
           'calibrated' -> NoiseModel.from_backend(get_fake_backend(), thermal_relaxation=thermal) (L4.4)
    """
    raise NotImplementedError
