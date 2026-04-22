#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_SSD1306.h>
#include <audio-classification-on-off_inferencing.h>  // Edge Impulse library

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

// === Raw audio model expects 16000 int16 samples ===
#define NUM_AUDIO_SAMPLES 16000
int16_t features[NUM_AUDIO_SAMPLES];  // raw audio buffer

void setup() {
  Serial.begin(115200);
  Wire.begin(4, 5);  // SDA, SCL

  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.println("Waiting for 'S'...");
  display.display();
}

void loop() {
  if (Serial.available() > 0 && Serial.read() == 'S') {
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("S received, receiving...");
    display.display();

    size_t received = 0;
    while (received < NUM_AUDIO_SAMPLES * 2) { // int16 = 2 bytes
      if (Serial.available() >= 2) {
        uint8_t low = Serial.read();
        uint8_t high = Serial.read();
        int16_t sample = (int16_t)((high << 8) | low);
        features[received / 2] = sample;
        received += 2;
      }
    }

    // Show inference starting
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("Running inference...");
    display.display();

    // ✅ Allocate float array on heap (avoid stack overflow)
    float* features_f = (float*)malloc(NUM_AUDIO_SAMPLES * sizeof(float));
    if (!features_f) {
      display.clearDisplay();
      display.setCursor(0, 0);
      display.println("Malloc failed!");
      display.display();
      return;
    }

    for (size_t i = 0; i < NUM_AUDIO_SAMPLES; i++) {
      features_f[i] = static_cast<float>(features[i]);
    }

    signal_t signal;
    numpy::signal_from_buffer(features_f, NUM_AUDIO_SAMPLES, &signal);
    ei_impulse_result_t result;

    EI_IMPULSE_ERROR err = run_classifier(&signal, &result, false);

    // Show result
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("Result:");
    for (size_t ix = 0; ix < EI_CLASSIFIER_LABEL_COUNT; ix++) {
      float value = result.classification[ix].value * 100.0f;
      display.printf("%s: %.1f%%\n", ei_classifier_inferencing_categories[ix], value);
    }
    display.display();
    delay(2000);

    // ✅ Free heap memory
    free(features_f);
  }
}
