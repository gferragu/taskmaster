import os
import ffmpeg
from extract import get_audio_stream
from convert_funcs import mp3_to_wav_copilot
from clip_funcs import clip_wav
from plot_funcs import plot_wave_and_spectrogram_shared

# os.environ["IMAGEIO_FFMPEG_EXE"] = "/Users/gferragut/miniconda3/envs/taskmasters/lib/python3.14/site-packages/imageio_ffmpeg"
# os.environ["IMAGEIO_FFMPEG_EXE"] = "usr/bin/ffmpeg"




def main():

    # Try just extracting audio
    # get_audio_stream(input="./data/Taskmaster-Series-20-Episode-1_720p.mp4", outdir="./data")
    # get_audio_stream(input="./data/Taskmaster-Series-6-Episode-1_1080p.mp4", outdir="./data")
    # get_audio_stream(input="./data/Every-Taskmaster-Opening-1080p.mp4", outdir="./data")

    # Convert .mp3s to the more easily manipulated .wav format
    # mp3_to_wav_copilot(input_path="./data/audio_Taskmaster-Series-6-Episode-1_1080p.mp3",
    #                 outdir="./data/audio_Taskmaster-Series-6-Episode-1_1080p.wav")
    # mp3_to_wav_copilot(input_path="./data/audio_Every-Taskmaster-Opening-1080p.mp3",
    #                 outdir="./data/audio_Every-Taskmaster-Opening-1080p.wav")

    # Clip a wav file based on a start time and duration
    # Try 11 min, 8 seconds, and a duration of 7 seconds for Series 6, Episode 1
    # t0 = 11 * 60 + 8    # Convert to seconds
    # dt = 7.0

    # clip_wav(input_path="./data/audio_Taskmaster-Series-6-Episode-1_1080p.wav",
    #            output_path="./data/clip_Taskmaster-Series-6-Episode-1_1080p-trans_clip.wav",
    #            start_time=t0,
    #            duration=dt)
    
    ## Try 23s on for the compilation file
    t0 = 23.3  # Convert to seconds
    dt = 2.7
    
    clip_wav(input_path="./data/audio_Every-Taskmaster-Opening-1080p.wav",
               output_path="./data/clip_audio_Every-Taskmaster-Opening-1080p-trans_clip2.wav",
               start_time=t0,
               duration=dt)
    
    # Plot the waveform and spectrogram of the clipped audio
    # fig, axes = plot_wave_and_spectrogram_shared(
    #     wav_path="./data/clip_Taskmaster-Series-6-Episode-1_1080p-trans_clip.wav",
    #     figsize=(10, 6),
    #     cmap='viridis',
    #     nfft=1024,
    #     noverlap=None   # Default to 50% overlap
    # )

    ## Plot the waveform and spectrogram of the clipped audio
    fig, axes = plot_wave_and_spectrogram_shared(
        wav_path="./data/clip_audio_Every-Taskmaster-Opening-1080p-trans_clip2.wav",
        figsize=(10, 6),
        cmap='viridis',
        nfft=1024,
        noverlap=None
    )

    lags_s, coeffs, fig = cross_correlate_wavs(file_a, file_b, max_lag_seconds=max_lag, show_plot=True)



if __name__ == "__main__":
    main()