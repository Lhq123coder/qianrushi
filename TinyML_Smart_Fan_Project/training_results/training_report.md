# 模型训练结果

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
- 样本数量：720
- 训练集：540
- 测试集：180

## 模型

- 模型类型：Decision Tree Classifier
- 最大深度：4
- 部署方式：导出为 C++ 条件判断函数，部署到 `include/tiny_model.h`

## 准确率

- 训练集准确率：0.9463
- 测试集准确率：0.9333

## 混淆矩阵

| actual \ predicted | sleep | eco | comfort | turbo |
| --- | ---: | ---: | ---: | ---: |
| sleep | 48 | 0 | 0 | 0 |
| eco | 0 | 41 | 0 | 0 |
| comfort | 1 | 1 | 38 | 1 |
| turbo | 0 | 2 | 7 | 41 |

## 部署说明

训练完成后，脚本将模型导出为 `predict(...)` 函数。ESP32 在 Wokwi 仿真中读取 4 个电位器输入，并调用该函数完成本地端侧推理。
