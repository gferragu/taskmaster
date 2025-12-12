import os
from pathlib import Path
from audio_extract import extract_audio
from convert_funcs import mp3_to_wav_copilot

def get_audio_stream(input="",outdir=""):

    fname = Path(input).name
    # extract_audio(input_path="./video.mp4", output_path="./audio.mp3")
    extract_audio(input_path=input, output_path=outdir + "/audio_" + fname)


def save_wav(input="",outdir=""):
    fname = Path(input).name
    new_wav = mp3_to_wav_copilot(input, outdir)

