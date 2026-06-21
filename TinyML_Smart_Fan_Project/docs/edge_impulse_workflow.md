# Edge Impulse 工作流

课程要求中明确提到了 `edge impulse`。本项目已经提供可上传的数据文件和可复现训练脚本，下面说明 Edge Impulse 中对应的训练链路。

## 1. 采集数据

Wokwi 仿真运行后，串口会周期性输出一行 CSV：

```text
CSV,23.40,48.20,210.00,18.00,sleep
```

字段含义如下：

```text
temperature,humidity,light,activity,label
```

你可以把这些行复制到本地 CSV 文件中，整理成 Edge Impulse 可上传的数据。

建议每个类别采集至少 40-60 条样本：

- `sleep`
- `eco`
- `comfort`
- `turbo`

本项目已经生成了一份训练数据：

- `data/training_dataset.csv`

## 2. 在 Edge Impulse 创建项目

建议项目名：

```text
tinyml-smart-fan
```

项目类型选择分类任务即可。

## 3. 上传数据

上传整理好的 CSV 文件，建议按标签拆成多个文件，或者在上传前先按标签整理。

可直接参考：

- [data/edge_impulse_sample.csv](/Users/lhq/Desktop/postgra1/嵌入式/TinyML_Smart_Fan_Project/data/edge_impulse_sample.csv)

## 4. 设计 Impulse

因为本项目是结构化数值输入，不是音频或图像，所以可以按“4 维特征分类”来讲：

- 输入特征：温度、湿度、光照、活动强度
- 输出标签：风扇模式

如果你在 Edge Impulse 中采用分类器训练，可以把本项目描述为：

```text
基于环境与活动状态的多特征端侧模式识别
```

## 5. 训练模型

训练目标：

- 提高四分类准确率
- 比较 `sleep / eco / comfort / turbo` 的混淆情况

项目内置训练脚本：

```bash
python3 scripts/train_model.py
```

该脚本会生成训练数据、训练 Decision Tree 四分类模型，并导出 ESP32 使用的 `include/tiny_model.h`。训练结果保存在：

- `training_results/training_report.md`
- `training_results/decision_tree.txt`

建议保留训练截图：

- 数据集概览
- 特征设置
- 训练过程
- 模型准确率
- 混淆矩阵

## 6. 部署到 PlatformIO 工程

当前工程的 [include/tiny_model.h](/Users/lhq/Desktop/postgra1/嵌入式/TinyML_Smart_Fan_Project/include/tiny_model.h) 是训练脚本导出的轻量模型，已经可以完成演示。

如果你后续从 Edge Impulse 导出 C++ 推理代码，可以有两种做法：

1. 保留当前 `main.cpp` 的输入读取和串口输出逻辑，只替换推理部分。
2. 将 Edge Impulse 导出的推理函数包装成与当前 `predict(...)` 类似的接口。

## 7. 文档中怎么写

文档建议强调下面几点：

- 本项目使用 `Wokwi` 模拟传感器输入，满足纯软件实现要求。
- 使用 `PlatformIO + VSCode` 完成 ESP32 工程开发。
- 使用 `Edge Impulse` 完成数据上传、训练和模型导出。
- 使用轻量模型在端侧完成实时分类，体现 tinyML 思路。
