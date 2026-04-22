import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import python_speech_features
import serial
import time
import os

# ==== CONFIGURATION ====
SERIAL_PORT = 'COM5'         # Change this to match your ESP32 COM port
BAUD_RATE = 115200
RECORD_SECONDS = 1
SAMPLE_RATE = 16000
MFCC_COEFFS = 13
FRAME_LEN = 0.02
FRAME_STRIDE = 0.02
PREEMPH = 0.98
FILTERS = 32
FFT_SIZE = 256
EXPECTED_FRAME_SIZE = 650  # Must match Edge Impulse model input size

# ==== STEP 1: RECORD AUDIO ====
print("Recording...")
recording = sd.rec(int(SAMPLE_RATE * RECORD_SECONDS), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
sd.wait()
print("Recording complete.")

# ==== STEP 2: SAVE AS WAV ====
wav_filename = "recorded.wav"
wav.write(wav_filename, SAMPLE_RATE, recording)
print(f"Saved to {wav_filename}")

# ==== STEP 3: LOAD & CONVERT TO MFCC ====
data = recording.flatten().astype(np.float32)

# Apply pre-emphasis
data = np.append(data[0], data[1:] - PREEMPH * data[:-1])

mfcc = python_speech_features.mfcc(
    data,
    samplerate=SAMPLE_RATE,
    winlen=FRAME_LEN,
    winstep=FRAME_STRIDE,
    numcep=MFCC_COEFFS,
    nfilt=FILTERS,
    nfft=FFT_SIZE,
    preemph=0.0,
    appendEnergy=True
)

mfcc_flat = mfcc.flatten()
if len(mfcc_flat) < EXPECTED_FRAME_SIZE:
    mfcc_flat = np.pad(mfcc_flat, (0, EXPECTED_FRAME_SIZE - len(mfcc_flat)), mode='constant')
else:
    mfcc_flat = mfcc_flat[:EXPECTED_FRAME_SIZE]

# Quantize to int8
mfcc_q = np.clip(mfcc_flat, -128, 127).astype(np.int8)
print(f"MFCC shape: {mfcc_q.shape}, sending {len(mfcc_q)} bytes")

# ==== STEP 4: SEND TO ESP32 ====
try:
    with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=2) as ser:
        time.sleep(5)  # Allow ESP32 to reboot
        ser.reset_input_buffer()

        # Send start byte
        ser.write(b'S')
        time.sleep(0.1)
        ser.write(mfcc_q.tobytes())
        print("MFCC data sent.")

        # ==== STEP 5: READ RESPONSE ====
        start = time.time()
        response = b""
        while time.time() - start < 5:
            if ser.in_waiting:
                response += ser.read(ser.in_waiting)
            time.sleep(0.1)

        if response:
            print("ESP32 response:", response.decode(errors="ignore").strip())
        else:
            print("Timeout or no response.")

except Exception as e:
    print(f"Error: {e}")
