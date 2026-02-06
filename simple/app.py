# **************************************************
# Import required modules
# **************************************************

import os
from rich import print
from typing import Final
from datetime import datetime

# For saving audio to a .wav file
import wave

# To handle CTRL+C for stopping recording
import signal

# For processing audio data
import numpy as np

# For recording audio
import sounddevice as sd

# **************************************************
# Audio configuration
# **************************************************

VERSION: Final[str] = "1.0"

# Number of audio channels (1 for mono, 2 for stereo)
CHANNELS: Final[int] = 1

# Sampling rate in Hz
SAMPLE_RATE: Final[int] = 44_100

# Duration of each audio chunk (in seconds)
CHUNK_DURATION: Final[float] = 0.1

# Number of samples per chunk
CHUNK_SIZE: Final[int] = int(SAMPLE_RATE * CHUNK_DURATION)

# **************************************************
# Global variables for managing recording
# **************************************************

# Flag to indicate if recording is ongoing
is_recording: bool = True

# List to store recorded audio data
frames: list[np.ndarray] = []

# **************************************************
# Define functions
# **************************************************


def handle_interrupt(signum, frame):
    """Handle the CTRL+C signal to stop recording."""

    global is_recording

    is_recording = False
    print("\n[blue][+] Recording stopped. Saving file...[/blue]")


def audio_callback(indata, frames_count, time, status):
    """Callback function to process audio data in real-time."""

    if status:
        print(f"[red[[-] Error: {status}![/red]", flush=True)

    frames.append(indata.copy())


def save_audio(output_file: str, audio_frames: list[np.ndarray]):
    """Save recorded audio to a .wav file."""

    if not audio_frames:
        print("[red][-] No audio data recorded. File not saved![/red]")
        return

    # Convert the list of numpy arrays to a single numpy array
    audio_data = np.concatenate(audio_frames, axis=0)

    # Normalize the audio data to 16-bit PCM format
    audio_data = (audio_data * 32_767).astype(dtype=np.int16)

    # Save the audio data to a .wav file
    with wave.open(f=output_file, mode="wb") as wave_file:
        # Set number of channels
        wave_file.setnchannels(nchannels=CHANNELS)

        # Set sample width (2 bytes for 16-bit PCM)
        wave_file.setsampwidth(sampwidth=2)

        # Set sampling rate
        wave_file.setframerate(framerate=SAMPLE_RATE)

        # Write audio data to the file
        wave_file.writeframes(data=audio_data.tobytes())

    print(f"[blue][+] Audio file saved as: {output_file}[/blue]")


def main() -> None:
    """Program entry point."""

    # Clear the console
    os.system(command="cls" if os.name == "nt" else "clear")

    # Print instructions
    print("Recording... Press CTRL+C to stop.")

    # Register the signal handler for CTRL+C
    signal.signal(
        signalnum=signal.SIGINT,
        handler=handle_interrupt,
    )

    # Generate a unique file name based on the current timestamp
    now: datetime = datetime.now()
    now_str: str = now.strftime(format="%Y_%m_%d_%H_%M_%S")
    output_file: str = f"recording_{now_str}.wav"

    # Start the audio stream
    with sd.InputStream(
        channels=CHANNELS,
        blocksize=CHUNK_SIZE,
        samplerate=SAMPLE_RATE,
        callback=audio_callback,
    ):
        # Keep recording until interrupted
        while is_recording:
            # Sleep to prevent busy-waiting
            sd.sleep(msec=100)

    # Save the recorded audio to a .wav file
    save_audio(
        audio_frames=frames,
        output_file=output_file,
    )


if __name__ == "__main__":
    main()
    print()
