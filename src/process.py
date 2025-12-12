#!/usr/bin/env python3
import argparse
import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve, resample

"""
Simple waveform convolution or cross-correlation between two audio files.

Usage:
    python clip.py input_signal.wav input_ir.wav output.wav [--op convolve|correlate] [--mode full|same|valid] [--no-normalize]

Both inputs are converted to mono. If sample rates differ the second file is resampled to match the first.
Output is 16-bit PCM by default.
"""

def read_mono(path):
    data, sr = sf.read(path, always_2d=True)
    # average channels to mono, keep float64 for processing
    mono = data.mean(axis=1)
    return mono.astype(np.float64), sr


def resample_to(x, src_sr, tgt_sr):
    if src_sr == tgt_sr:
        return x
    new_len = int(round(len(x) * float(tgt_sr) / src_sr))
    if new_len < 1:
        raise ValueError("Resampled signal would be empty")
    return resample(x, new_len)


def convolve_signals(x, h, mode="full"):
    return fftconvolve(x, h, mode=mode)


def correlate_signals(x, h, mode="full"):
    # cross-correlation: correlate(x, h) = convolution(x, reverse(h))
    return fftconvolve(x, h[::-1], mode=mode)


def normalize_to_int16(y):
    max_abs = np.max(np.abs(y))
    if max_abs <= 0:
        return np.zeros_like(y, dtype=np.int16)
    y_norm = y / max_abs
    y_int16 = (y_norm * 32767.0).astype(np.int16)
    return y_int16


# def main():
#     p = argparse.ArgumentParser(description="Convolve or cross-correlate two audio files (waveform).")
#     p.add_argument("input_signal", help="First audio file (will set target samplerate)")
#     p.add_argument("input_ir", help="Second audio file (convolver / to correlate with)")
#     p.add_argument("output", help="Output WAV file")
#     p.add_argument("--op", choices=("convolve", "correlate"), default="correlate", help="Operation to perform")
#     p.add_argument("--mode", choices=("full", "same", "valid"), default="full", help="Convolution/correlation mode")
#     p.add_argument("--no-normalize", action="store_true", help="Do not normalize output to full scale")
#     args = p.parse_args()

#     x, sr_x = read_mono(args.input_signal)
#     h, sr_h = read_mono(args.input_ir)

#     # Resample second signal to match first's sample rate if needed
#     if sr_h != sr_x:
#         h = resample_to(h, sr_h, sr_x)
#         sr_h = sr_x

#     if args.op == "convolve":
#         y = convolve_signals(x, h, mode=args.mode)
#     else:
#         y = correlate_signals(x, h, mode=args.mode)

#     if not args.no_normalize:
#         out = normalize_to_int16(y)
#         subtype = "PCM_16"
#         sf.write(args.output, out, sr_x, subtype=subtype)
#     else:
#         # write as float32 if not normalizing
#         sf.write(args.output, y.astype(np.float32), sr_x, subtype="FLOAT")


# if __name__ == "__main__":
#     main()