# Unlimited-OCR GUI 开关通断图识别工具

基于百度Unlimited-OCR的图形化工具，专门用于识别辅助开关通断图并整理成表格。

## 功能特性

- 📷 支持图像上传和PDF文档识别
- 🔄 自动识别开关通断状态（ON/OFF/合闸/分闸）
- 📊 将识别结果整理成结构化表格
- 💾 支持导出为Excel/CSV格式
- 🎨 图形化界面，操作简单

## 系统要求

- Python 3.8+
- NVIDIA GPU（推荐8GB+显存）
- CUDA 11.8+ 或 CUDA 12.x

## 安装步骤

### 1. 安装Python依赖

```bash
pip install -r requirements.txt
```

### 2. 安装PyTorch（根据你的CUDA版本）

```bash
# CUDA 12.x
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### 3. 下载模型

首次运行时会自动从Hugging Face下载Unlimited-OCR模型（约7GB），需要稳定的网络连接。

如果下载慢，可以手动下载后放到本地：
```bash
# 使用huggingface-cli下载
huggingface-cli download baidu/Unlimited-OCR --local-dir ./models/Unlimited-OCR
```

## 使用方法

### 启动程序

```bash
python gui.py
```

### 识别流程

1. **加载模型**：首次启动会自动下载模型（约5-10分钟）
2. **上传图片**：点击"选择图片"或"选择PDF"上传开关通断图
3. **开始识别**：点击"开始识别"按钮，等待OCR处理
4. **查看结果**：识别结果会显示在表格中
5. **导出数据**：点击"导出Excel"或"导出CSV"保存结果

### 支持的图片格式

- 图片：JPG, JPEG, PNG, BMP, TIFF
- 文档：PDF（自动转换为图像处理）

## 配置说明

编辑 `config.py` 可调整以下参数：

- `MODEL_NAME`: 模型名称或本地路径
- `DEVICE`: 计算设备（cuda/cpu）
- `IMAGE_SIZE`: 图像处理尺寸
- `MAX_LENGTH`: 最大输出长度
- `OUTPUT_DIR`: 默认输出目录

## 开关通断图识别说明

程序会对OCR结果进行智能解析，识别以下类型的开关状态：

- **通/断**（中文）：通、断
- **ON/OFF**（英文）：ON、OFF
- **合闸/分闸**：合、分、合闸、分闸
- **闭合/断开**：闭合、断开
- **√/×**：打勾为通，打叉为断

## 项目结构

```
.
├── gui.py              # GUI主程序
├── ocr_engine.py       # OCR引擎封装
├── switch_parser.py    # 开关状态解析器
├── config.py           # 配置文件
├── requirements.txt    # 依赖包列表
├── README.md           # 说明文档
├── models/             # 模型缓存目录
└── outputs/            # 识别结果输出目录
```

## 常见问题

### Q: 模型下载太慢怎么办？
A: 可以配置镜像源或手动下载后放到本地。参考安装步骤第3步。

### Q: 显存不足怎么办？
A: 可以尝试以下方法：
- 在config.py中减小IMAGE_SIZE（如从1024改为640）
- 使用CPU模式（速度会很慢）
- 分批处理大图片

### Q: 识别准确率不高？
A: 确保上传的图片清晰，建议：
- 图片分辨率300DPI以上
- 避免倾斜和模糊
- 光照均匀

## 技术栈

- **GUI框架**: Tkinter
- **OCR引擎**: Unlimited-OCR (基于DeepSeek-OCR)
- **深度学习框架**: PyTorch
- **数据处理**: Pandas, OpenCV
- **导出功能**: OpenPyXL, CSV

## 许可证

本项目基于Unlimited-OCR开源项目开发，遵循Apache 2.0许可证。

## 致谢

- [Unlimited-OCR](https://github.com/baidu/Unlimited-OCR) - 百度开源的OCR模型
- [DeepSeek-OCR](https://github.com/deepseek-ai/DeepSeek-OCR) - DeepSeek开源的OCR项目

## 联系方式

如有问题或建议，欢迎提交Issue或Pull Request。
