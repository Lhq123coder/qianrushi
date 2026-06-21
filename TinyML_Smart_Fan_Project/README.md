# TinyML Smart Fan Project

这是一个面向课程项目 4 的纯软件 tinyML 作业工程，使用：

- `VSCode + PlatformIO`
- `Wokwi`
- `ESP32`
- 轻量端侧分类模型

项目主题是：`基于多传感器仿真的智能风扇模式识别`。

## 演示效果

Wokwi 中 4 个电位器分别模拟：

- 温度
- 湿度
- 环境光
- 人体活动强度

ESP32 读取这 4 路输入后，在本地运行一个小型分类模型，将当前状态识别为：

- `sleep`
- `eco`
- `comfort`
- `turbo`

并通过：

- 串口输出分类结果
- 4 个状态 LED 指示当前模式

## 目录结构

- [src/main.cpp](/Users/lhq/Desktop/postgra1/嵌入式/TinyML_Smart_Fan_Project/src/main.cpp)
- [include/tiny_model.h](/Users/lhq/Desktop/postgra1/嵌入式/TinyML_Smart_Fan_Project/include/tiny_model.h)
- [diagram.json](/Users/lhq/Desktop/postgra1/嵌入式/TinyML_Smart_Fan_Project/diagram.json)
- [docs/edge_impulse_workflow.md](/Users/lhq/Desktop/postgra1/嵌入式/TinyML_Smart_Fan_Project/docs/edge_impulse_workflow.md)
- [docs/project_report.md](/Users/lhq/Desktop/postgra1/嵌入式/TinyML_Smart_Fan_Project/docs/project_report.md)
- [data/edge_impulse_sample.csv](/Users/lhq/Desktop/postgra1/嵌入式/TinyML_Smart_Fan_Project/data/edge_impulse_sample.csv)

## 运行方法

1. 用 VSCode 打开 [TinyML_Smart_Fan_Project](/Users/lhq/Desktop/postgra1/嵌入式/TinyML_Smart_Fan_Project)
2. 安装 PlatformIO 扩展
3. 运行 `PlatformIO: Build`
4. 打开 Wokwi 仿真
5. 观察串口输出和 LED 亮灯模式

## 说明

当前工程内置了一个可离线演示的轻量分类模型，方便你先完成仿真和展示。

如果老师检查 `Edge Impulse` 使用过程，可以按 [docs/edge_impulse_workflow.md](/Users/lhq/Desktop/postgra1/嵌入式/TinyML_Smart_Fan_Project/docs/edge_impulse_workflow.md) 中的流程，把串口导出的 CSV 上传到 Edge Impulse 重新训练，再将导出的参数替换当前模型。
