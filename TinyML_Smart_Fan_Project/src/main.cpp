#include <Arduino.h>

#include "tiny_model.h"

namespace {

constexpr int kTempPin = 34;
constexpr int kHumidityPin = 35;
constexpr int kLightPin = 32;
constexpr int kActivityPin = 33;

constexpr int kSleepLedPin = 18;
constexpr int kEcoLedPin = 19;
constexpr int kComfortLedPin = 21;
constexpr int kTurboLedPin = 22;

constexpr unsigned long kSampleIntervalMs = 500;
constexpr int kSamplesPerRead = 8;

unsigned long last_sample_ms = 0;

float read_average_adc(int pin) {
  long sum = 0;
  for (int i = 0; i < kSamplesPerRead; ++i) {
    sum += analogRead(pin);
    delay(2);
  }
  return static_cast<float>(sum) / static_cast<float>(kSamplesPerRead);
}

float adc_to_range(float adc_value, float min_value, float max_value) {
  const float ratio = tinyml::clampf(adc_value / 4095.0f, 0.0f, 1.0f);
  return min_value + ratio * (max_value - min_value);
}

void set_mode_leds(int label) {
  digitalWrite(kSleepLedPin, label == tinyml::kSleep ? HIGH : LOW);
  digitalWrite(kEcoLedPin, label == tinyml::kEco ? HIGH : LOW);
  digitalWrite(kComfortLedPin, label == tinyml::kComfort ? HIGH : LOW);
  digitalWrite(kTurboLedPin, label == tinyml::kTurbo ? HIGH : LOW);
}

void print_probability_table(const tinyml::Prediction& prediction) {
  Serial.print("probs: ");
  for (int i = 0; i < tinyml::kOutputSize; ++i) {
    Serial.print(tinyml::label_name(i));
    Serial.print("=");
    Serial.print(prediction.probabilities[i], 3);
    if (i < tinyml::kOutputSize - 1) {
      Serial.print(", ");
    }
  }
  Serial.println();
}

void run_led_self_test() {
  const int modes[] = {
      tinyml::kSleep, tinyml::kEco, tinyml::kComfort, tinyml::kTurbo};
  for (int mode : modes) {
    set_mode_leds(mode);
    delay(250);
  }
  set_mode_leds(-1);
}

}  // namespace

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);

  pinMode(kSleepLedPin, OUTPUT);
  pinMode(kEcoLedPin, OUTPUT);
  pinMode(kComfortLedPin, OUTPUT);
  pinMode(kTurboLedPin, OUTPUT);
  run_led_self_test();

  Serial.println();
  Serial.println("TinyML Smart Fan Demo");
  Serial.println("Inputs: temp, humidity, light, activity");
  Serial.println("Modes: sleep, eco, comfort, turbo");
  Serial.println("CSV format for Edge Impulse: temperature,humidity,light,activity,label");
}

void loop() {
  const unsigned long now = millis();
  if (now - last_sample_ms < kSampleIntervalMs) {
    return;
  }

  last_sample_ms = now;

  const float raw_temp = read_average_adc(kTempPin);
  const float raw_humidity = read_average_adc(kHumidityPin);
  const float raw_light = read_average_adc(kLightPin);
  const float raw_activity = read_average_adc(kActivityPin);

  const float temperature_c = adc_to_range(raw_temp, 18.0f, 36.0f);
  const float humidity_percent = adc_to_range(raw_humidity, 35.0f, 85.0f);
  const float light_level = adc_to_range(raw_light, 0.0f, 1000.0f);
  const float activity_percent = adc_to_range(raw_activity, 0.0f, 100.0f);

  const tinyml::Prediction prediction =
      tinyml::predict(temperature_c, humidity_percent, light_level,
                      activity_percent);

  set_mode_leds(prediction.label);

  Serial.print("temp=");
  Serial.print(temperature_c, 1);
  Serial.print("C, humidity=");
  Serial.print(humidity_percent, 1);
  Serial.print("%, light=");
  Serial.print(light_level, 0);
  Serial.print(", activity=");
  Serial.print(activity_percent, 0);
  Serial.print("% => mode=");
  Serial.print(tinyml::label_name(prediction.label));
  Serial.print(" (");
  Serial.print(tinyml::label_description(prediction.label));
  Serial.print("), fan_speed=");
  Serial.print(tinyml::fan_speed_percent(prediction.label));
  Serial.print("%, confidence=");
  Serial.println(prediction.confidence, 3);

  print_probability_table(prediction);

  Serial.print("CSV,");
  Serial.print(temperature_c, 2);
  Serial.print(",");
  Serial.print(humidity_percent, 2);
  Serial.print(",");
  Serial.print(light_level, 2);
  Serial.print(",");
  Serial.print(activity_percent, 2);
  Serial.print(",");
  Serial.println(tinyml::label_name(prediction.label));

  Serial.println();
}
