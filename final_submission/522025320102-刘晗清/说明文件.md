# 课程项目最终提交说明

## 基本信息

- 项目题目：端设备 tinyML 应用开发
- 具体实现：基于 Wokwi 仿真的 tinyML 智能风扇模式识别系统
- 姓名：刘晗清
- 学号：522025320102
- 班级：专硕4班
- 组员信息：单人项目，无其他成员

## 项目简介

本项目使用纯软件方式实现 tinyML 应用开发，开发环境包括 `VSCode`、`PlatformIO`、`Wokwi` 和 `Edge Impulse`。系统在 Wokwi 中模拟温度、湿度、光照和人体活动强度 4 路输入，在 ESP32 端部署轻量分类模型，对当前环境状态进行实时识别，并输出对应的风扇模式。

识别结果包括 4 类：

- `sleep`
- `eco`
- `comfort`
- `turbo`

系统通过串口打印分类结果，并使用 4 个 LED 显示当前模式。

本项目训练了一个 Decision Tree 四分类模型。训练数据文件为 `data/training_dataset.csv`，训练脚本为 `scripts/train_model.py`，训练结果为 `training_results/training_report.md`。训练完成后，模型被导出到 `include/tiny_model.h` 并部署到 ESP32 仿真工程中。

## 实现内容

### 1. 仿真输入

在 Wokwi 中使用 4 个电位器模拟传感器：

- 电位器 1：温度
- 电位器 2：湿度
- 电位器 3：光照
- 电位器 4：活动强度

### 2. 端侧推理

ESP32 周期性读取 4 路 ADC 输入，将其映射为实际量纲，并送入本地轻量分类模型进行推理，得到当前风扇模式及置信度。

模型输入为温度、湿度、光照和活动强度，输出类别为 `sleep`、`eco`、`comfort`、`turbo`。训练结果显示模型可完成四分类识别，并能够在 Wokwi 中实时展示模式切换。

### 3. 结果显示

- 串口输出实时输入值、分类结果和概率分布
- 蓝灯显示 `sleep`
- 绿灯显示 `eco`
- 黄灯显示 `comfort`
- 红灯显示 `turbo`

### 4. Edge Impulse 工作流

程序会自动输出 CSV 格式数据，可用于整理训练集并上传到 Edge Impulse。项目文档中给出了完整的数据采集、上传、训练和替换模型流程。

## 项目文件说明

- `src/main.cpp`：主程序入口
- `include/tiny_model.h`：轻量分类模型
- `diagram.json`：Wokwi 仿真电路
- `data/edge_impulse_sample.csv`：样例训练数据
- `docs/edge_impulse_workflow.md`：Edge Impulse 使用说明

## 运行方法

1. 在 VSCode 中打开项目目录
2. 使用 PlatformIO 编译工程
3. 打开 Wokwi 仿真
4. 调节 4 个电位器
5. 观察串口输出与 LED 模式变化

## 完成情况

- 已完成纯软件 tinyML 项目搭建
- 已完成 ESP32 端模型部署
- 已完成 Wokwi 仿真环境配置
- 已完成样例数据和 Edge Impulse 工作流文档
- 已完成工程编译验证
- 已完成运行截图和演示视频整理
