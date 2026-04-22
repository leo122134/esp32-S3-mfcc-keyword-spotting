import sounddevice as sd
import numpy as np
import serial
import time
import scipy.io.wavfile as wavfile

# === Configuration ===
DURATION = 1  # seconds
SAMPLE_RATE = 16000
FILENAME = "recorded.wav"
SERIAL_PORT = 'COM5'
BAUD_RATE = 115200

# === Step 1: Record Audio ===
print("Recording...")
audio = sd.rec(int(SAMPLE_RATE * DURATION), samplerate=SAMPLE_RATE, channels=1, dtype='float32')
sd.wait()
print("Recording complete.")

# Save to WAV (optional, for debugging)
wavfile.write(FILENAME, SAMPLE_RATE, (audio * 32767).astype(np.int16))

# === Step 2: Prepare Raw Audio ===
raw_audio = (audio.flatten() * 32767).astype(np.int16)
raw_bytes = raw_audio.tobytes()
print(f"Sending {len(raw_audio)} samples ({len(raw_bytes)} bytes)")

# === Step 3: Send to ESP32 ===
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=2)
    time.sleep(2)  # wait for ESP32 reset

    ser.reset_input_buffer()
    ser.write(b'S')        # Start signal
    ser.write(raw_bytes)   # Send audio
    print("Raw audio data sent.")

    # === Step 4: Read and Print ESP32 Response ===
    time.sleep(0.5)  # Wait for inference to complete

    print("ESP32 response:")
    while ser.in_waiting:
        line = ser.readline()
        try:
            print(line.decode().strip())
        except UnicodeDecodeError:
            print("Non-text response:", line)

    ser.close()

except serial.SerialException as e:
    print("Serial error:", e)
