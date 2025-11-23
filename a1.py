
import threading
import sys
import time
import pyaudio
import numpy as np
import matplotlib.pyplot as plt
import wave
import speech_recognition as sr
from speech_recognition import AudioData

stop_event = threading.Event()

def wait_for_enter():
    input("\nPress Enter to stop recording...\n")
    stop_event.set()

    def spinner():
        spinner_chars = '|/-\\'
        idx = 0
        while not stop_event.is_set():
            sys.stdout.write('\rRercording...' + spinner_chars[idx % len(spinner_chars)])
            sys.stdout.flush()
            idx += 1
            time.sleep(0.1)
        sys.stdout.write('\rRecording stopped.            \n')
        
    def record_until_enter():
        CHUNK = 1024
        FORMAT = pyaudio.paInt16 
        CHANNELS = 1
        RATE = 16000

        p = pyaudio.PyAudio()

        stream = p.open(format=FORMAT,
                    channels=CHANNELS,
                    rate=RATE,
                    input=True,
                    frames_per_buffer=CHUNK)
        
        frames = []

        # Start threads
    stop_event.clear()
    threading.Thread(target=wait_for_enter, daemon=True).start()
    threading.Thread(target=spinner, daemon=True).start()

    while not stop_event.is_set():
        data = stream.read(CHUNK)
        frames.append(data)

    stream.stop_stream()
    stream.close()
    p.terminate()

    audio_data = b''.join(frames)
    sample_width = p.get_sample_size(FORMAT)

    return audio_data, RATE, sample_width 


def save_audio(data, rate, width, filename="audio.wav"):
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(width)
        wf.setframerate(rate)
        wf.writeframes(data)
    print(f"\nAudio saved as: {filename}")


def transcribe_audio(data, rate, width, filename="transcription.txt"):
    recognizer = sr.Recognizer()
    audio = AudioData(data, rate, width)

    try:
        text = recognizer.recognize_google(audio)
        print("\nTranscription:")
        print(text)

        with open(filename, "w", encoding="utf-8") as f:
            f.write(text)

        print(f"\nTranscription saved as: {filename}")

    except sr.UnknownValueError:
        print("\nCould not understand audio.")
    except sr.RequestError:
        print("\nSpeech Recognition service error.")

def show_waveform(data, rate):
    audio_np = np.frombuffer(data, dtype=np.int16)
    time_axis = np.linspace(0, len(audio_np) / rate, num=len(audio_np))

    plt.figure(figsize=(10, 4))
    plt.plot(time_axis, audio_np)
    plt.title("Audio Waveform")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Amplitude")
    plt.tight_layout()
    plt.show()



def main():
    print("Starting audio recording.")

    data, rate, width = record_until_enter()

    save_audio(data, rate, width)
    transcribe_audio(data, rate, width)
    show_waveform(data, rate)


if __name__ == "__main__":
    main()

    






