# 🎙️ MFCC Keyword Spotting on ESP32-S3
> Real-time voice command detection using MFCC audio features, Edge Impulse, and ESP32-S3 with OLED display output.

[![Edge Impulse](https://img.shields.io/badge/Edge%20Impulse-Project-blue)](https://studio.edgeimpulse.com/studio/759252)
[![Platform](https://img.shields.io/badge/Platform-ESP32--S3-red)](https://www.espressif.com/)
[![Model](https://img.shields.io/badge/Model-Quantized%20int8-green)]()
[![Accuracy](https://img.shields.io/badge/Accuracy-86.3%25-brightgreen)]()
[![License](https://img.shields.io/badge/License-MIT-yellow)]()

---

## 📌 Project Overview

This project implements **keyword spotting** on an **ESP32-S3** microcontroller using **MFCC (Mel-Frequency Cepstral Coefficients)** audio features. Audio is recorded on a PC, processed into raw audio or MFCC features, and sent **serially** to the ESP32-S3, which runs an **Edge Impulse TinyML model** to classify the voice command. Results are displayed in real-time on an **OLED screen**.

### 🎯 Keywords Detected
| Label | Description |
|-------|-------------|
| `ON` | Voice command to turn something on |
| `OFF` | Voice command to turn something off |
| `_NOISE` | Background noise / silence |
| `_UNKNOWN` | Unknown / unrecognized speech |

---

## 🔗 Links

| Resource | Link |
|----------|------|
| 🧠 Edge Impulse Project | [View on Edge Impulse](https://studio.edgeimpulse.com/studio/759252) |
| 📦 Arduino Firmware | [`audio_classification_original_model.ino`](./audio_classification_orignal_model_copy_20250807035528.ino) |
| 🐍 MFCC Explained Script | [`mfcc_explained.py`](./mfcc_explained.py) |
| 📡 Serial Audio Sender | [`working-audio_classification-sending-raw-audio-to-esp32-success.py`](./working-audio_classification-sending-raw-audio-to-esp32-success.py) |

---

## 📊 Model Results

> Model version: **Quantized (int8)** — optimized for edge deployment

### Training Performance (Validation Set)

| Metric | Value |
|--------|-------|
| ✅ Accuracy | **86.3%** |
| 📉 Loss | **0.44** |
| 📈 Area under ROC Curve | **0.97** |
| 🎯 Weighted Avg Precision | **0.87** |
| 🔁 Weighted Avg Recall | **0.86** |
| 🏆 Weighted Avg F1 Score | **0.86** |

### Confusion Matrix

| | _NOISE | _UNKNOWN | OFF | ON |
|---|---|---|---|---|
| **_NOISE** | **99.1%** | 0.9% | 0% | 0% |
| **_UNKNOWN** | 2.4% | **74.8%** | 15.9% | 6.9% |
| **OFF** | 1.8% | 4.4% | **92.1%** | 1.8% |
| **ON** | 1.6% | 5.6% | 12.7% | **80.2%** |
| **F1 Score** | 0.97 | 0.81 | 0.82 | 0.85 |

### ⚡ On-Device Performance (EON™ Compiler — RAM Optimized)

| Metric | Value |
|--------|-------|
| ⏱️ Inferencing Time | **4 ms** |
| 🧠 Peak RAM Usage | **12.5 KB** |
| 💾 Flash Usage | **46.1 KB** |

---

## 🛠️ Hardware & Software

### Hardware
- **ESP32-S3** microcontroller
- **SSD1306 OLED Display** (128x64, I2C)
- PC microphone (for audio capture)
- USB Serial cable

### Software & Libraries
- [Edge Impulse Studio](https://edgeimpulse.com/) — model training & deployment
- Arduino IDE with Edge Impulse SDK
- `Adafruit_SSD1306` — OLED display driver
- Python: `sounddevice`, `librosa`, `python_speech_features`, `pyserial`, `numpy`

---

## 🏗️ System Architecture

```
🎤 PC Microphone
       │
       ▼
 Python Script
 (Record 1 sec @ 16kHz)
       │
       ▼
 Raw Audio / MFCC
 Feature Extraction
       │
       ▼ Serial (COM5, 115200 baud)
       │
       ▼
    ESP32-S3
 (Edge Impulse Inference)
       │
       ▼
  OLED Display
 (Shows label + confidence %)
```

---

## 🚀 Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/mfcc-keyword-spotting.git
cd mfcc-keyword-spotting
```

### 2. Install Python Dependencies
```bash
pip install sounddevice numpy scipy librosa python_speech_features pyserial matplotlib
```

### 3. Flash the ESP32-S3
1. Open `audio_classification_orignal_model_copy_20250807035528.ino` in Arduino IDE
2. Install the Edge Impulse library exported from your project
3. Install `Adafruit_SSD1306` via Library Manager
4. Select **ESP32-S3** board and correct COM port
5. Upload the sketch

### 4. Run the Python Audio Sender
```bash
# Send raw audio to ESP32
python working-audio_classification-sending-raw-audio-to-esp32-success.py
```
> Make sure to set the correct `SERIAL_PORT` (e.g., `COM5` on Windows, `/dev/ttyUSB0` on Linux)

### 5. Watch Results on OLED
The display will show:
```
Result:
_noise:  2.1%
_unknown: 3.4%
off:     1.2%
on:     93.3%
```

---

## 📁 File Structure

```
📦 mfcc-keyword-spotting
 ┣ 📄 audio_classification_orignal_model_copy_20250807035528.ino  # ESP32 firmware
 ┣ 📄 mfcc_explained.py                                           # MFCC visualization script
 ┣ 📄 working-audio_classification-sending-raw-audio-to-esp32-success.py  # Raw audio sender
 ┣ 📄 WORKING-audio-sending-to-esp-test-3.py                      # MFCC feature sender
 ┗ 📄 README.md
```

---

## 🔧 How It Works

### MFCC Feature Extraction
MFCC (Mel-Frequency Cepstral Coefficients) mimics how the human ear perceives sound. The audio pipeline:
1. **Record** 1 second of audio at 16 kHz
2. **Pre-emphasis** filter to boost high frequencies
3. **Frame** the signal into 20ms windows
4. **Apply FFT** and Mel filterbank
5. **Compute cepstral coefficients** (13 MFCCs)
6. **Flatten & quantize** to int8 for serial transmission

### Serial Communication Protocol
- PC sends a `'S'` start byte to signal the ESP32
- Followed by 16,000 int16 raw audio samples (32,000 bytes) or 650 int8 MFCC values
- ESP32 receives, runs inference, and displays the result

---

## 📈 MFCC Visualization

Run the explanation script to visualize MFCC features from any `.wav` file:
```bash
python mfcc_explained.py
```
This plots a heatmap of the 13 MFCC coefficients over time frames.

---

## 📝 Notes
- The model is quantized to **int8** for minimal memory footprint on the ESP32-S3
- OLED is connected via I2C on pins **SDA=4, SCL=5**
- Inferencing runs in just **4ms** — well within real-time constraints
- The `_UNKNOWN` class helps reject out-of-vocabulary words gracefully

---

## 🙏 Acknowledgements
- [Edge Impulse](https://edgeimpulse.com/) for the TinyML training platform
- [Espressif](https://www.espressif.com/) for the ESP32-S3
- [Adafruit](https://www.adafruit.com/) for the SSD1306 library
