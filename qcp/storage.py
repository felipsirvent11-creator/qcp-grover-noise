# ---------- L8: saving and plotting ----------
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt

from . import config

__all__ = ["load_or_run", "set_plot_style", "savefig"]


def load_or_run(name: str, run_function) -> pd.DataFrame:
    """Load results/<name>.csv if it exists and USE_CACHE is True; otherwise call run_function(), save and return it.

    Read config.USE_CACHE and config.RESULTS_DIR at call time.
    """
    raise NotImplementedError


def set_plot_style() -> None:
    """Common matplotlib style for all figures (font sizes, grid, colours)."""
    raise NotImplementedError


def savefig(fig, name: str) -> None:
    """Save a figure as figures/<name>.pdf (folder: config.FIG_DIR)."""
    raise NotImplementedError
