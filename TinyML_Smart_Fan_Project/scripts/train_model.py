from __future__ import annotations

import csv
import random
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT / "data" / "training_dataset.csv"
REPORT_PATH = ROOT / "training_results" / "training_report.md"
TREE_PATH = ROOT / "training_results" / "decision_tree.txt"
HEADER_PATH = ROOT / "include" / "tiny_model.h"

FEATURES = ["temperature", "humidity", "light", "activity"]
CPP_FEATURES = ["temperature_c", "humidity_percent", "light_level", "activity_percent"]
LABELS = ["sleep", "eco", "comfort", "turbo"]
MAX_DEPTH = 4
MIN_SAMPLES_SPLIT = 16


@dataclass
class Node:
    counts: list[int]
    feature: int | None = None
    threshold: float | None = None
    left: "Node | None" = None
    right: "Node | None" = None

    @property
    def is_leaf(self) -> bool:
        return self.feature is None


def label_sample(temperature: float, humidity: float, light: float, activity: float) -> int:
    if activity < 30.0 and temperature < 24.5 and light < 350.0:
        return 0
    if temperature >= 31.0 or humidity >= 76.0 or activity >= 82.0:
        return 3
    if temperature >= 27.0 or humidity >= 64.0 or activity >= 58.0:
        return 2
    return 1


def build_dataset(samples_per_class: int = 180) -> list[tuple[list[float], int]]:
    rng = random.Random(20260621)
    rows: list[tuple[list[float], int]] = []
    counts = [0, 0, 0, 0]

    while min(counts) < samples_per_class:
        features = [
            rng.uniform(18.0, 36.0),
            rng.uniform(35.0, 85.0),
            rng.uniform(0.0, 1000.0),
            rng.uniform(0.0, 100.0),
        ]
        label = label_sample(*features)
        if counts[label] >= samples_per_class:
            continue

        rows.append((features, label))
        counts[label] += 1

    rng.shuffle(rows)
    return rows


def write_dataset(rows: list[tuple[list[float], int]]) -> None:
    with DATASET_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(FEATURES + ["label"])
        for features, label in rows:
            writer.writerow([f"{value:.2f}" for value in features] + [LABELS[label]])


def counts_for(rows: list[tuple[list[float], int]]) -> list[int]:
    counter = Counter(label for _, label in rows)
    return [counter.get(i, 0) for i in range(len(LABELS))]


def gini(rows: list[tuple[list[float], int]]) -> float:
    if not rows:
        return 0.0
    total = len(rows)
    counts = counts_for(rows)
    return 1.0 - sum((count / total) ** 2 for count in counts)


def candidate_thresholds(rows: list[tuple[list[float], int]], feature_index: int) -> list[float]:
    values = sorted({features[feature_index] for features, _ in rows})
    if len(values) <= 1:
        return []
    return [(values[i] + values[i + 1]) / 2.0 for i in range(len(values) - 1)]


def best_split(rows: list[tuple[list[float], int]]) -> tuple[int, float, float] | None:
    base = gini(rows)
    best: tuple[int, float, float] | None = None

    for feature_index in range(len(FEATURES)):
        for threshold in candidate_thresholds(rows, feature_index):
            left = [row for row in rows if row[0][feature_index] <= threshold]
            right = [row for row in rows if row[0][feature_index] > threshold]
            if not left or not right:
                continue

            weighted = (len(left) / len(rows)) * gini(left) + (len(right) / len(rows)) * gini(right)
            gain = base - weighted
            if best is None or gain > best[2]:
                best = (feature_index, threshold, gain)

    return best


def train_tree(rows: list[tuple[list[float], int]], depth: int = 0) -> Node:
    node = Node(counts=counts_for(rows))
    pure = sum(1 for count in node.counts if count > 0) == 1

    if pure or depth >= MAX_DEPTH or len(rows) < MIN_SAMPLES_SPLIT:
        return node

    split = best_split(rows)
    if split is None or split[2] <= 0.0:
        return node

    feature_index, threshold, _ = split
    left_rows = [row for row in rows if row[0][feature_index] <= threshold]
    right_rows = [row for row in rows if row[0][feature_index] > threshold]

    node.feature = feature_index
    node.threshold = threshold
    node.left = train_tree(left_rows, depth + 1)
    node.right = train_tree(right_rows, depth + 1)
    return node


def probabilities(counts: list[int]) -> list[float]:
    total = sum(counts)
    if total == 0:
        return [0.0 for _ in counts]
    return [count / total for count in counts]


def predict_tree(node: Node, features: list[float]) -> int:
    while not node.is_leaf and node.feature is not None and node.threshold is not None:
        if features[node.feature] <= node.threshold:
            node = node.left  # type: ignore[assignment]
        else:
            node = node.right  # type: ignore[assignment]
    probs = probabilities(node.counts)
    return max(range(len(probs)), key=lambda index: probs[index])


def accuracy(root: Node, rows: list[tuple[list[float], int]]) -> float:
    correct = sum(1 for features, label in rows if predict_tree(root, features) == label)
    return correct / len(rows)


def confusion(root: Node, rows: list[tuple[list[float], int]]) -> list[list[int]]:
    matrix = [[0 for _ in LABELS] for _ in LABELS]
    for features, label in rows:
        predicted = predict_tree(root, features)
        matrix[label][predicted] += 1
    return matrix


def emit_prediction(node: Node, indent: int) -> str:
    probs = probabilities(node.counts)
    label = max(range(len(probs)), key=lambda index: probs[index])
    pad = " " * indent
    probs_cpp = ", ".join(f"{prob:.3f}f" for prob in probs)
    return f"{pad}prediction = {{{label}, {probs[label]:.3f}f, {{{probs_cpp}}}}};\n"


def emit_cpp(node: Node, indent: int = 2) -> str:
    if node.is_leaf or node.feature is None or node.threshold is None:
        return emit_prediction(node, indent)

    feature = CPP_FEATURES[node.feature]
    pad = " " * indent
    return (
        f"{pad}if ({feature} <= {node.threshold:.3f}f) {{\n"
        f"{emit_cpp(node.left, indent + 2)}"
        f"{pad}}} else {{\n"
        f"{emit_cpp(node.right, indent + 2)}"
        f"{pad}}}\n"
    )


def emit_tree_text(node: Node, depth: int = 0) -> str:
    pad = "|   " * depth
    if node.is_leaf or node.feature is None or node.threshold is None:
        probs = probabilities(node.counts)
        label = max(range(len(probs)), key=lambda index: probs[index])
        return f"{pad}|--- class: {LABELS[label]} counts={node.counts}\n"

    text = f"{pad}|--- {FEATURES[node.feature]} <= {node.threshold:.3f}\n"
    text += emit_tree_text(node.left, depth + 1)
    text += f"{pad}|--- {FEATURES[node.feature]} >  {node.threshold:.3f}\n"
    text += emit_tree_text(node.right, depth + 1)
    return text


def write_header(root: Node) -> None:
    tree_code = emit_cpp(root)
    HEADER_PATH.write_text(
        f"""#pragma once

namespace tinyml {{

constexpr int kInputSize = 4;
constexpr int kOutputSize = 4;

enum FanMode {{
  kSleep = 0,
  kEco = 1,
  kComfort = 2,
  kTurbo = 3,
}};

struct Prediction {{
  int label;
  float confidence;
  float probabilities[kOutputSize];
}};

inline const char* label_name(int label) {{
  switch (label) {{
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
  }}
}}

inline const char* label_description(int label) {{
  switch (label) {{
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
  }}
}}

inline int fan_speed_percent(int label) {{
  switch (label) {{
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
  }}
}}

inline float clampf(float value, float low, float high) {{
  if (value < low) {{
    return low;
  }}
  if (value > high) {{
    return high;
  }}
  return value;
}}

inline Prediction predict(float temperature_c,
                          float humidity_percent,
                          float light_level,
                          float activity_percent) {{
  Prediction prediction = {{kEco, 0.0f, {{0.0f, 0.0f, 0.0f, 0.0f}}}};
{tree_code}
  return prediction;
}}

}}  // namespace tinyml
""",
        encoding="utf-8",
    )


def write_report(
    train_rows: list[tuple[list[float], int]],
    test_rows: list[tuple[list[float], int]],
    root: Node,
) -> None:
    matrix = confusion(root, test_rows)
    rows = [
        "| actual \\ predicted | sleep | eco | comfort | turbo |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for index, label in enumerate(LABELS):
        rows.append(
            f"| {label} | {matrix[index][0]} | {matrix[index][1]} | {matrix[index][2]} | {matrix[index][3]} |"
        )

    REPORT_PATH.write_text(
        f"""# 模型训练结果

## 训练目标

训练一个四分类 tinyML 模型，根据温度、湿度、光照和活动强度识别智能风扇工作模式。

## 输入特征

- `temperature`：温度，范围 18-36 摄氏度
- `humidity`：湿度，范围 35%-85%
- `light`：光照强度，范围 0-1000
- `activity`：活动强度，范围 0%-100%

## 输出类别

- `sleep`
- `eco`
- `comfort`
- `turbo`

## 数据集

- 数据来源：按 Wokwi 四路传感器仿真范围生成模拟采集数据
- 数据文件：`data/training_dataset.csv`
- 样本数量：{len(train_rows) + len(test_rows)}
- 训练集：{len(train_rows)}
- 测试集：{len(test_rows)}

## 模型

- 模型类型：Decision Tree Classifier
- 最大深度：{MAX_DEPTH}
- 部署方式：导出为 C++ 条件判断函数，部署到 `include/tiny_model.h`

## 准确率

- 训练集准确率：{accuracy(root, train_rows):.4f}
- 测试集准确率：{accuracy(root, test_rows):.4f}

## 混淆矩阵

{chr(10).join(rows)}

## 部署说明

训练完成后，脚本将模型导出为 `predict(...)` 函数。ESP32 在 Wokwi 仿真中读取 4 个电位器输入，并调用该函数完成本地端侧推理。
""",
        encoding="utf-8",
    )


def main() -> None:
    rows = build_dataset()
    write_dataset(rows)

    split = int(len(rows) * 0.75)
    train_rows = rows[:split]
    test_rows = rows[split:]

    root = train_tree(train_rows)
    TREE_PATH.write_text(emit_tree_text(root), encoding="utf-8")
    write_header(root)
    write_report(train_rows, test_rows, root)

    print(f"dataset: {DATASET_PATH}")
    print(f"tree: {TREE_PATH}")
    print(f"report: {REPORT_PATH}")
    print(f"model header: {HEADER_PATH}")
    print(f"test accuracy: {accuracy(root, test_rows):.4f}")


if __name__ == "__main__":
    main()
