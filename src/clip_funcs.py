from pathlib import Path
import wave
from typing import Optional

def clip_wav(input_path: str, start_time: float, duration: Optional[float], output_path: Optional[str] = None) -> str:
    """
    Read a WAV file, clip it from `start_time` (seconds) for `duration` (seconds),
    and write the result to `output_path`. If `duration` is None, clip to end.
    Returns the path to the written file.

    Raises:
      FileNotFoundError, ValueError, wave.Error
    """
    inp = Path(input_path)
    if not inp.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")
    if start_time < 0:
        raise ValueError("start_time must be >= 0")
    if duration is not None and duration <= 0:
        raise ValueError("duration must be > 0 or None")

    with wave.open(str(inp), "rb") as src:
        nchannels = src.getnchannels()
        sampwidth = src.getsampwidth()
        framerate = src.getframerate()
        nframes = src.getnframes()
        comptype = src.getcomptype()
        compname = src.getcompname()

        start_time_frame = int(round(start_time * framerate))
        start_time_frame = max(0, min(start_time_frame, nframes))

        if duration is None:
            end_frame = nframes
        else:
            end_frame = start_time_frame + int(round(duration * framerate))
            end_frame = max(start_time_frame, min(end_frame, nframes))

        num_frames = end_frame - start_time_frame

        src.setpos(start_time_frame)
        frames = src.readframes(num_frames)

    # determine output path
    if output_path is None:
        base = inp.with_suffix("")  # drop .wav (if present)
        candidate = base.name + "_clip.wav"
        out = inp.with_name(candidate)
        i = 1
        while out.exists():
            out = inp.with_name(f"{base.name}_clip_{i}.wav")
            i += 1
    else:
        out = Path(output_path)

    # write clipped data
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as dst:
        dst.setnchannels(nchannels)
        dst.setsampwidth(sampwidth)
        dst.setframerate(framerate)
        # setcomptype is optional for wave writers, set if available
        try:
            dst.setcomptype(comptype, compname)
        except Exception:
            pass
        dst.writeframes(frames)

    return str(out)