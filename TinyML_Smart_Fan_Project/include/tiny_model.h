#pragma once

namespace tinyml {

constexpr int kInputSize = 4;
constexpr int kOutputSize = 4;

enum FanMode {
  kSleep = 0,
  kEco = 1,
  kComfort = 2,
  kTurbo = 3,
};

struct Prediction {
  int label;
  float confidence;
  float probabilities[kOutputSize];
};

inline const char* label_name(int label) {
  switch (label) {
    case kSleep:
      return "sleep";
    case kEco:
      return "eco";
    case kComfort:
      return "comfort";
    case kTurbo:
      return "turbo";
    default:
      return "unknown";
  }
}

inline const char* label_description(int label) {
  switch (label) {
    case kSleep:
      return "night mode";
    case kEco:
      return "energy saving";
    case kComfort:
      return "comfort cooling";
    case kTurbo:
      return "maximum airflow";
    default:
      return "unknown";
  }
}

inline int fan_speed_percent(int label) {
  switch (label) {
    case kSleep:
      return 20;
    case kEco:
      return 45;
    case kComfort:
      return 70;
    case kTurbo:
      return 100;
    default:
      return 0;
  }
}

inline float clampf(float value, float low, float high) {
  if (value < low) {
    return low;
  }
  if (value > high) {
    return high;
  }
  return value;
}

inline Prediction predict(float temperature_c,
                          float humidity_percent,
                          float light_level,
                          float activity_percent) {
  Prediction prediction = {kEco, 0.0f, {0.0f, 0.0f, 0.0f, 0.0f}};
  if (temperature_c <= 27.029f) {
    if (light_level <= 349.942f) {
      if (activity_percent <= 28.923f) {
        if (temperature_c <= 24.782f) {
          prediction = {0, 1.000f, {1.000f, 0.000f, 0.000f, 0.000f}};
        } else {
          prediction = {1, 0.700f, {0.000f, 0.700f, 0.300f, 0.000f}};
        }
      } else {
        if (activity_percent <= 57.779f) {
          prediction = {1, 0.780f, {0.024f, 0.780f, 0.146f, 0.049f}};
        } else {
          prediction = {2, 0.619f, {0.000f, 0.000f, 0.619f, 0.381f}};
        }
      }
    } else {
      if (humidity_percent <= 64.339f) {
        if (activity_percent <= 59.743f) {
          prediction = {1, 1.000f, {0.000f, 1.000f, 0.000f, 0.000f}};
        } else {
          prediction = {2, 0.760f, {0.000f, 0.000f, 0.760f, 0.240f}};
        }
      } else {
        if (humidity_percent <= 76.188f) {
          prediction = {2, 0.917f, {0.000f, 0.000f, 0.917f, 0.083f}};
        } else {
          prediction = {3, 1.000f, {0.000f, 0.000f, 0.000f, 1.000f}};
        }
      }
    }
  } else {
    if (temperature_c <= 30.916f) {
      if (activity_percent <= 81.700f) {
        if (humidity_percent <= 74.767f) {
          prediction = {2, 1.000f, {0.000f, 0.000f, 1.000f, 0.000f}};
        } else {
          prediction = {3, 1.000f, {0.000f, 0.000f, 0.000f, 1.000f}};
        }
      } else {
        prediction = {3, 1.000f, {0.000f, 0.000f, 0.000f, 1.000f}};
      }
    } else {
      prediction = {3, 1.000f, {0.000f, 0.000f, 0.000f, 1.000f}};
    }
  }

  return prediction;
}

}  // namespace tinyml
