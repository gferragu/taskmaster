import wave
import numpy as np
import os
import matplotlib.pyplot as plt



# def plot_audio_stream(input=""):

#     signal_wave = wave.open(input, 'r')

def plot_wave_and_spectrogram(wav_path, figsize=(10, 6), cmap='viridis', nfft=1024, noverlap=None):
    """
    Read a .wav file and plot waveform (top) and spectrogram (bottom).
    Returns (fig, axes).
    """

    with wave.open(wav_path, 'rb') as wf:
        n_channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        framerate = wf.getframerate()
        n_frames = wf.getnframes()
        frames = wf.readframes(n_frames)

    # Convert bytes to numpy array depending on sample width
    if sampwidth == 1:
        data = np.frombuffer(frames, dtype=np.uint8).astype(np.float32) - 128.0
    elif sampwidth == 2:
        data = np.frombuffer(frames, dtype=np.int16).astype(np.float32)
    elif sampwidth == 3:
        # 24-bit little-endian to int32
        a = np.frombuffer(frames, dtype=np.uint8)
        a = a.reshape(-1, 3)
        data = (a[:, 0].astype(np.int32)
                | (a[:, 1].astype(np.int32) << 8)
                | (a[:, 2].astype(np.int32) << 16))
        sign = data & 0x800000
        data = data.astype(np.int32)
        data = data - (sign << 1)
        data = data.astype(np.float32)
    else:
        # fallback: try int16
        data = np.frombuffer(frames, dtype=np.int16).astype(np.float32)

    # If multi-channel, convert to mono by averaging channels
    if n_channels > 1:
        data = data.reshape(-1, n_channels)
        data = data.mean(axis=1)

    # Normalize to -1..1
    max_val = np.max(np.abs(data)) if data.size else 1.0
    if max_val > 0:
        data = data / max_val

    times = np.linspace(0, n_frames / framerate, num=len(data))

    if noverlap is None:
        noverlap = nfft // 2

    # Using the parameter layout='constrained' to avoid failing shared x axis issues
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=figsize, layout='constrained')

    axes[0].plot(times, data, linewidth=0.6)
    axes[0].set_ylabel('Amplitude')
    axes[0].set_title(os.path.basename(wav_path))
    axes[0].grid(True, alpha=0.3)

    Pxx, freqs, bins, im = axes[1].specgram(data, NFFT=nfft, Fs=framerate, noverlap=noverlap, cmap=cmap)
    axes[1].set_ylabel('Frequency (Hz)')
    axes[1].set_xlabel('Time (s)')

    fig.colorbar(im, ax=axes[1], label='Intensity (dB)')

    # Will break code due to some layout engine issues with colorbars
    # plt.tight_layout()
    plt.show()

    return fig, axes

def plot_wave_and_spectrogram_shared(wav_path, figsize=(10, 6), cmap='viridis', nfft=1024, noverlap=None):
    """
    Call the existing plot_wave_and_spectrogram, then force both subplots to use the same x-axis scale
    (0 .. duration of the wav file). Returns (fig, axes).
    """
    fig, axes = plot_wave_and_spectrogram(wav_path, figsize=figsize, cmap=cmap, nfft=nfft, noverlap=noverlap)

    # compute duration from the wav file header
    with wave.open(wav_path, 'rb') as wf:
        n_frames = wf.getnframes()
        framerate = wf.getframerate()
    duration = n_frames / framerate if framerate else 0.0

    # enforce identical x-limits on both axes
    for ax in axes:
        ax.set_xlim(0.0, duration)

    # axes[1].sharex(axes[0])

    # redraw / update
    fig.canvas.draw_idle()

    return fig, axes