from pathlib import Path
from pydub import AudioSegment



def mp3_to_wav(input="",outdir=""):
    fname = Path(input).name
    stream = AudioSegment.from_mp3(input)
    return stream.export(outdir, format="wav")


def mp3_to_wav_copilot(input_path, outdir=None):
    input_path = Path(input_path)
    if input_path.suffix.lower() != ".mp3":
        raise ValueError("input_path must be an .mp3 file")

    # Determine output file path
    if outdir:
        out_path = Path(outdir)
        # If outdir looks like a directory (no suffix) or explicitly a directory, place file inside it
        if out_path.suffix == "":
            out_path.mkdir(parents=True, exist_ok=True)
            out_file = out_path / f"{input_path.stem}.wav"
        else:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_file = out_path
    else:
        out_file = input_path.with_suffix(".wav")

    # Perform conversion using existing helper
    mp3_to_wav(str(input_path), str(out_file))

    return out_file