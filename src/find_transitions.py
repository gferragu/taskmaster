from find_transitions import cross_correlate_wavs
from typing import Tuple
import numpy as np
from scipy.io import wavfile
from scipy import signal
import sys

"""
find_transitions.py

Provides a function to cross-correlate two .wav files and plot the
normalized cross-correlation coefficients.

Usage:
    lags_s, coeffs, fig = cross_correlate_wavs("a.wav", "b.wav")
"""

import matplotlib.pyplot as plt


def _to_mono_float(wav: np.ndarray) -> np.ndarray:
    # convert stereo to mono and ints to float in [-1, 1]
    if wav.ndim > 1:
        wav = wav.mean(axis=1)
    if np.issubdtype(wav.dtype, np.integer):
        # scale by max integer value for signed ints
        info = np.iinfo(wav.dtype)
        max_val = max(abs(info.min), info.max)
        return (wav.astype(np.float64) / float(max_val))
    return wav.astype(np.float64)


def cross_correlate_wavs(
    path_a: str,
    path_b: str,
    max_lag_seconds: float = None,
    resample_when_needed: bool = True,
    show_plot: bool = True,
) -> Tuple[np.ndarray, np.ndarray, plt.Figure]:
    """
    Cross-correlate two .wav files and return normalized cross-correlation
    coefficients and a matplotlib Figure with the plot.

    Returns:
        lags_seconds (np.ndarray): lags in seconds (from -(len(b)-1)/sr to (len(a)-1)/sr)
        coeffs (np.ndarray): normalized cross-correlation coefficients (range approx [-1, 1])
        fig (plt.Figure): Matplotlib figure object (plot is created even if show_plot False)

    Parameters:
        path_a, path_b: paths to .wav files
        max_lag_seconds: if provided, crop results to +/- this many seconds
        resample_when_needed: if True and sample rates differ, resample b to match a
        show_plot: whether to call plt.show() before returning
    """
    sr_a, data_a = wavfile.read(path_a)
    sr_b, data_b = wavfile.read(path_b)

    a = _to_mono_float(data_a)
    b = _to_mono_float(data_b)

    # resample if necessary
    if sr_a != sr_b:
        if not resample_when_needed:
            raise ValueError(f"Sample rates differ: {sr_a} vs {sr_b}. Set resample_when_needed=True to resample.")
        # resample b to sr_a
        new_len = int(round(len(b) * sr_a / sr_b))
        b = signal.resample(b, new_len)
        sr_b = sr_a

    sr = sr_a
    N = len(a)
    M = len(b)

    # compute full cross-correlation (no normalization yet)
    corr = signal.correlate(a, b, mode="full", method="fft")
    lags = np.arange(-M + 1, N)  # in samples

    # precompute cumulative sums of squares for fast per-lag energy computation
    sx2 = np.concatenate(([0.0], np.cumsum(a * a)))
    sy2 = np.concatenate(([0.0], np.cumsum(b * b)))

    coeffs = np.zeros_like(corr, dtype=np.float64)

    # compute normalized coefficient for each lag using overlapping segment energies
    for i, lag in enumerate(lags):
        # overlap in a: [start_x, end_x)
        start_x = max(0, lag)
        end_x = min(N, lag + M)
        overlap_len = end_x - start_x
        if overlap_len <= 0:
            coeffs[i] = 0.0
            continue
        start_y = max(0, -lag)
        end_y = start_y + overlap_len

        sum_x2 = sx2[end_x] - sx2[start_x]
        sum_y2 = sy2[end_y] - sy2[start_y]
        denom = np.sqrt(sum_x2 * sum_y2)
        if denom <= 0:
            coeffs[i] = 0.0
        else:
            coeffs[i] = corr[i] / denom

    # convert lags to seconds
    lags_seconds = lags.astype(np.float64) / float(sr)

    # crop by max_lag_seconds if requested
    if max_lag_seconds is not None:
        mask = np.abs(lags_seconds) <= float(max_lag_seconds)
        lags_seconds = lags_seconds[mask]
        coeffs = coeffs[mask]

    # create plot
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(lags_seconds, coeffs, lw=1)
    ax.set_xlabel("Lag (s)")
    ax.set_ylabel("Normalized cross-correlation")
    ax.set_title(f"Cross-correlation: {path_a} vs {path_b}")
    ax.grid(True)

    # mark peak
    peak_idx = np.argmax(np.abs(coeffs))
    peak_lag = lags_seconds[peak_idx]
    peak_val = coeffs[peak_idx]
    ax.axvline(peak_lag, color="red", linestyle="--", alpha=0.7)
    ax.plot(peak_lag, peak_val, "ro")
    ax.annotate(f"peak: {peak_val:.3f} @ {peak_lag:.3f}s", xy=(peak_lag, peak_val),
                xytext=(5, 5), textcoords="offset points")

    fig.tight_layout()

    if show_plot:
        plt.show()

    return lags_seconds, coeffs, fig


# if __name__ == "__main__":

#     if len(sys.argv) < 3:
#         print("Usage: python find_transitions.py fileA.wav fileB.wav [max_lag_seconds]")
#         sys.exit(1)

#     file_a = sys.argv[1]
#     file_b = sys.argv[2]
#     max_lag = float(sys.argv[3]) if len(sys.argv) >= 4 else None

#     lags_s, coeffs, fig = cross_correlate_wavs(file_a, file_b, max_lag_seconds=max_lag, show_plot=True)
#     # lags_s and coeffs are available for further processing