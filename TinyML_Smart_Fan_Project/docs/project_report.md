# 课程项目说明文档

## 1. 项目名称

基于 Wokwi 仿真的 tinyML 智能风扇模式识别系统

## 2. 项目目标

本项目面向课程项目 4“端设备 tinyML 应用开发”，使用纯软件方式完成从仿真、数据采集、模型训练到端侧部署的完整流程。

系统通过 Wokwi 仿真 4 路环境与行为输入：

- 温度
- 湿度
- 光照
- 活动强度

并在 ESP32 端运行轻量分类模型，实时识别风扇工作模式：

- 睡眠模式 `sleep`
- 节能模式 `eco`
- 舒适模式 `comfort`
- 强力模式 `turbo`

## 3. 技术栈

- `tinyML`
- `Edge Impulse`
- `VSCode`
- `PlatformIO`
- `Wokwi`
- `ESP32`

## 4. 系统设计

### 4.1 输入层

在 Wokwi 中使用 4 个电位器替代实体传感器，实现纯软件仿真：

- 电位器 1：模拟温度
- 电位器 2：模拟湿度
- 电位器 3：模拟光照
- 电位器 4：模拟活动强度

ESP32 通过 ADC 读取输入值，并映射到实际量纲范围。

### 4.2 模型层

模型输入为 4 维特征向量：

```text
[temperature, humidity, light, activity]
```

模型输出为 4 个类别的概率分布：

```text
[sleep, eco, comfort, turbo]
```

推理结果取最大概率对应的标签，并输出置信度。

本项目训练了一个 Decision Tree 四分类模型，训练数据来自 Wokwi 传感器仿真范围生成的模拟采集数据。训练脚本位于 `scripts/train_model.py`，训练数据位于 `data/training_dataset.csv`，训练结果位于 `training_results/training_report.md`。

### 4.3 输出层

系统输出包括：

- 串口打印当前传感器状态
- 串口打印分类结果和各类别概率
- 4 个 LED 指示当前风扇模式

## 5. 功能实现

### 5.1 数据采集

程序会在串口周期性打印 CSV 数据，可直接保存为训练数据：

```text
CSV,23.40,48.20,210.00,18.00,sleep
```

### 5.2 端侧推理

训练完成后，模型被导出为 C++ 条件判断函数，部署在 `include/tiny_model.h`。ESP32 本地执行推理，不依赖云端服务，符合 tinyML 的低资源、端侧推理思路。

### 5.3 结果展示

不同模式对应不同 LED：

- 蓝灯：sleep
- 绿灯：eco
- 黄灯：comfort
- 红灯：turbo

## 6. 运行步骤

1. 在 VSCode 中打开工程
2. 可选：运行 `python3 scripts/train_model.py` 重新训练并导出模型
3. 使用 PlatformIO 编译项目
4. 启动 Wokwi 仿真
5. 调节 4 个电位器
6. 观察串口输出与 LED 变化

## 7. 项目亮点

- 满足课程要求中的 `tinyML + edge impulse + vscode + platformio + wokwi`
- 纯软件实现，不依赖实体硬件
- 包含可复现训练脚本、训练数据集和测试集评估结果
- 支持实时交互，演示效果直观
- 结构清晰，便于后续替换成真实 Edge Impulse 导出模型

## 8. 可扩展方向

- 将电位器替换为 Wokwi 中的真实传感器器件
- 接入 PWM 风扇或舵机，形成闭环控制
- 使用 Edge Impulse 重新训练更高精度模型
- 增加异常告警模式和历史数据统计
