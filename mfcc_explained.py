import librosa
import numpy as np
import matplotlib.pyplot as plt

# ---------------------------
# 1. Load audio (2 seconds)
# ---------------------------
file_path = "test.wav"   # Your 2-second audio file
signal, sr = librosa.load(file_path, sr=16000)  # Load at 16 kHz

# Ensure exactly 2 seconds (32000 samples)
desired_length = 2 * sr
if len(signal) < desired_length:
    # pad with zeros
    signal = np.pad(signal, (0, desired_length - len(signal)))
else:
    # trim extra audio
    signal = signal[:desired_length]

# ---------------------------
# 2. Compute MFCC
# ---------------------------
mfcc = librosa.feature.mfcc(
    y=signal,
    sr=sr,
    n_mfcc=13,          # 13 MFCC coefficients
    n_fft=512,          # FFT window size
    hop_length=320,     # 20 ms stride (0.02 sec * 16000)
    win_length=320      # 20 ms window
)

print("MFCC shape:", mfcc.shape)  # (13, number_of_frames)

# ---------------------------
# 3. Display MFCC as a heatmap
# ---------------------------
plt.imshow(mfcc, aspect='auto', origin='lower')
plt.title("MFCC Features")
plt.xlabel("Frames")
plt.ylabel("MFCC Coefficients")
plt.show()
