# 🏭 Industrial Drawing Recognition v2.0

基于百度Unlimited-OCR的工业图纸智能识别系统，专门用于识别辅助开关通断图并自动整理成结构化表格。

[![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)](https://github.com/xiaowulai-s/Industrial-Drawing-Recognition/releases)
[![Python](https://img.shields.io/badge/python-3.8+-green.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-Apache%202.0-orange.svg)](LICENSE)

---

## ✨ 核心特性

### 🎯 智能OCR识别

- **工业图纸专用优化** - 针对开关通断图专门优化
- **多格式支持** - JPG/PNG/PDF/BMP/TIFF
- **高精度识别** - 基于百度Unlimited-OCR模型
- **GPU加速** - CUDA支持，速度提升20-30倍
- **批量处理** - 支持多文件批量识别

### 🔄 智能状态解析

**自动识别多种表述方式**:
- 中文: 通/断、合/分、合闸/分闸、闭合/断开
- 英文: ON/OFF
- 符号: √/×/✓/✗
- 数字: 1/0
- 自定义关键词

### 📊 数据管理

- **结构化表格** - 序号、名称、状态、原始文本、置信度
- **颜色标识** - 通=绿色，断=红色，一目了然
- **多标签展示** - 表格视图、原始文本、统计信息
- **数据导出** - Excel (.xlsx) / CSV (.csv)
- **统计报告** - 总数、通/断占比、未知数量

### 🖥️ 用户友好

- **图形化界面** - Tkinter GUI，无需命令行
- **实时进度** - 处理进度实时显示
- **一键操作** - 上传→识别→导出，三步完成
- **跨平台支持** - Windows/Linux/macOS

---

## 🚀 快速开始

### 环境要求

- **Python**: 3.8 或更高版本
- **GPU**: NVIDIA GPU（推荐8GB+显存）
- **CUDA**: 11.8+ 或 12.x
- **RAM**: 8GB+
- **磁盘**: 至少15GB空闲空间

### 安装

#### 方法1: 一键安装（推荐）

```bash
# 克隆仓库
git clone https://github.com/xiaowulai-s/Industrial-Drawing-Recognition.git
cd Industrial-Drawing-Recognition

# 运行智能安装脚本
python install.py
```

#### 方法2: 手动安装

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 安装PyTorch (CUDA 12.1)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# 3. 验证安装
python verify.py
```

#### CPU版本安装（仅用于测试）

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### 使用

#### 方式1: 使用启动脚本（最简单）

```bash
# Windows
双击运行: 启动程序.bat

# Linux/macOS
./start.sh
```

#### 方式2: 直接启动

```bash
python run.py
```

#### 方式3: 开发模式

```bash
python gui.py
```

### 首次使用流程

```
1. 启动程序
   ↓
2. 点击"加载模型"（首次需下载7GB，约10分钟）
   ↓
3. 选择开关通断图（支持JPG/PNG/PDF）
   ↓
4. 点击"开始识别"
   ↓
5. 查看结果表格（通=绿色，断=红色）
   ↓
6. 导出Excel/CSV
```

---

## 📖 使用示例

### GUI界面使用

```python
# 1. 启动程序
python run.py

# 2. 在GUI中操作：
#    - 点击"加载模型"
#    - 点击"选择图片"
#    - 点击"开始识别"
#    - 查看结果
#    - 点击"导出Excel"
```

### 代码调用

```python
from ocr_engine import OCREngine
from switch_parser import SwitchParser

# 创建引擎
engine = OCREngine()
engine.load_model()

# 识别图片
result = engine.infer_single_image("switch_diagram.jpg")

# 解析开关状态
parser = SwitchParser()
switches = parser.parse_text(result)

# 查看结果
for switch in switches:
    print(f"{switch.name}: {switch.status}")

# 导出Excel
parser.to_excel(switches, "result.xlsx")
```

### PDF识别

```python
# 识别PDF文档
result = engine.infer_pdf("switches.pdf")

# 解析所有页面
switches = parser.parse_text(result)

# 导出
parser.to_excel(switches, "switches.xlsx")
```

### 批量处理

```python
import os
from pathlib import Path

# 批量处理文件夹
input_dir = "./input_images"
output_dir = "./results"

for img_path in Path(input_dir).glob("*.jpg"):
    result = engine.infer_single_image(str(img_path))
    switches = parser.parse_text(result)

    output_file = Path(output_dir) / f"{img_path.stem}.xlsx"
    parser.to_excel(switches, str(output_file))
```

---

## 🎯 支持的开关状态

### 通状态关键词

```
通、ON、合、合闸、闭合、√、✓、是、YES、1、↑、→
```

### 断状态关键词

```
断、OFF、分、分闸、断开、×、✗、否、NO、0、↓、←
```

### 自定义关键词

编辑 `config.py` 添加自定义关键词：

```python
ON_KEYWORDS = ["通", "ON", "合", ...] + ["你的关键词"]
OFF_KEYWORDS = ["断", "OFF", "分", ...] + ["你的关键词"]
```

---

## ⚙️ 配置说明

### 图像处理配置

```python
# config.py

# 图像处理模式
IMAGE_MODE = "gundam"  # "gundam"（快速）或 "base"（精准）

# 图像尺寸
IMAGE_SIZE = 640  # 512（快速）/ 640（平衡）/ 1024（精准）

# 裁剪模式
CROP_MODE = True

# 最大输出长度
MAX_LENGTH = 32768
```

### 设备配置

```python
# 使用GPU（推荐）
DEVICE = "cuda"

# 使用CPU（仅测试）
DEVICE = "cpu"
```

### 输出配置

```python
# 输出目录
OUTPUT_DIR = "./outputs"

# 模型缓存目录
MODEL_CACHE_DIR = "./models"
```

---

## 📦 打包为独立程序

### 使用PyInstaller（简单）

```bash
# 安装
pip install pyinstaller

# 打包
pyinstaller --onefile --windowed --name "开关通断图OCR识别工具" gui.py

# 输出: dist/开关通断图OCR识别工具.exe
```

### 使用Nuitka（推荐，体积更小）

```bash
# 安装
pip install nuitka

# 打包
python -m nuitka --standalone --onefile --enable-plugin=tk-inter gui.py

# 输出: dist/gui.exe
```

### 使用打包脚本

```bash
# 运行打包脚本
python build.py

# 按提示选择即可
```

**打包大小**:
- PyInstaller: ~3GB
- Nuitka: ~1.5GB

**注意**: 不含模型文件（7GB），首次运行会提示下载。

详见: [BUILD.md](BUILD.md)

---

## 🗂️ 项目结构

```
Industrial-Drawing-Recognition/
├── gui.py                 # GUI主程序 (23KB)
├── ocr_engine.py          # OCR引擎封装 (12KB)
├── switch_parser.py       # 开关状态解析器 (14KB)
├── config.py              # 配置文件
├── run.py                 # 简化启动脚本
├── start.py               # 环境检查启动脚本
├── test.py                # 功能测试脚本
├── verify.py              # 安装验证脚本
├── install.py             # 智能安装脚本
├── build.py               # 打包脚本
│
├── requirements.txt       # Python依赖
├── requirements-dev.txt   # 开发依赖
├── .gitignore             # Git配置
│
├── 启动程序.bat            # Windows一键启动
│
├── README.md              # 本文件
├── USAGE.md               # 详细使用教程
├── INSTALL.md             # 安装指南
├── BUILD.md               # 打包指南
├── QUICKSTART.md          # 快速上手指南
├── CHANGELOG.md           # 更新日志
└── LICENSE                # 开源许可证
```

---

## 📊 性能参考

### 识别速度

| 硬件配置 | 图像大小 | 处理时间 | 显存占用 | 推荐度 |
|---------|---------|---------|---------|--------|
| RTX 3090 (24GB) | 1024x1024 | 3-5秒 | ~12GB | ⭐⭐⭐⭐⭐ |
| RTX 3080 (10GB) | 640x640 | 2-3秒 | ~6GB | ⭐⭐⭐⭐⭐ |
| RTX 3060 (12GB) | 640x640 | 2-4秒 | ~7GB | ⭐⭐⭐⭐ |
| CPU (i7) | 640x640 | 30-60秒 | ~8GB RAM | ⭐⭐ |

### 准确率

| 图纸类型 | 准确率 | 说明 |
|---------|--------|------|
| 清晰表格 | >95% | 印刷体，300DPI+ |
| 一般图片 | 85-95% | 拍照或扫描 |
| 模糊图片 | 60-85% | 光照不均或倾斜 |

---

## 🛠️ 技术栈

### 核心技术

| 技术 | 用途 | 版本 |
|------|------|------|
| Python | 编程语言 | 3.8+ |
| Tkinter | GUI框架 | 内置 |
| Unlimited-OCR | OCR引擎 | 最新 |
| PyTorch | 深度学习框架 | 2.0+ |

### 依赖库

| 库名 | 用途 |
|------|------|
| transformers | HuggingFace模型库 |
| accelerate | 加速推理 |
| PyMuPDF | PDF处理 |
| Pillow | 图像处理 |
| Pandas | 数据处理 |
| OpenPyXL | Excel导出 |

### 打包工具

| 工具 | 特点 |
|------|------|
| PyInstaller | 简单易用 |
| Nuitka | 体积小，启动快 |

---

## 📚 文档导航

### 新手入门

- **[QUICKSTART.md](QUICKSTART.md)** - 5分钟快速上手
- **[USAGE.md](USAGE.md)** - 详细使用教程
- **[INSTALL.md](INSTALL.md)** - 安装指南

### 进阶指南

- **[BUILD.md](BUILD.md)** - 打包为EXE完整指南
- **[CHANGELOG.md](CHANGELOG.md)** - 版本更新日志
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - 贡献指南

### 问题排查

- **[USAGE.md#常见问题](USAGE.md)** - 常见问题解答
- GitHub Issues - 提交问题反馈

---

## 🗺️ 路线图

### v2.0（当前版本）✅

- ✅ 完整的GUI界面
- ✅ OCR识别引擎
- ✅ 智能状态解析
- ✅ 数据导出功能
- ✅ 批量处理支持
- ✅ 完整文档

### v2.1（计划中）

- [ ] 识别准确率优化（目标>95%）
- [ ] 批量处理性能提升
- [ ] 进度保存和恢复
- [ ] 配置文件管理
- [ ] 多语言支持

### v2.2（计划中）

- [ ] 模型微调支持
- [ ] 自定义关键词模板
- [ ] 历史记录管理
- [ ] 数据统计分析

### v3.0（未来）

- [ ] Web版本
- [ ] API服务
- [ ] 云端识别
- [ ] 移动端支持

---

## 🤝 贡献

欢迎贡献代码、报告问题或提出建议！

### 如何贡献

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 贡献指南

详见 [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 📄 许可证

本项目基于 [Unlimited-OCR](https://github.com/baidu/Unlimited-OCR) 开发，
遵循 **Apache 2.0** 许可证。

详见 [LICENSE](LICENSE) 文件。

---

## 🙏 致谢

- [百度 Unlimited-OCR](https://github.com/baidu/Unlimited-OCR) - 强大的OCR引擎
- [DeepSeek-OCR](https://github.com/deepseek-ai/DeepSeek-OCR) - 开源OCR项目
- [Hugging Face](https://huggingface.co/) - 模型托管平台
- [PyTorch](https://pytorch.org/) - 深度学习框架

---

## 📞 联系方式

- **GitHub**: https://github.com/xiaowulai-s/Industrial-Drawing-Recognition
- **Issues**: https://github.com/xiaowulai-s/Industrial-Drawing-Recognition/issues
- **讨论**: https://github.com/xiaowulai-s/Industrial-Drawing-Recognition/discussions

---

## ⭐ Star History

如果这个项目对你有帮助，请给个Star⭐支持一下！

[![Star History Chart](https://api.star-history.com/svg?repos=xiaowulai-s/Industrial-Drawing-Recognition&type=Date)](https://star-history.com/#xiaowulai-s/Industrial-Drawing-Recognition&Date)

---

**版本**: 2.0.0
**更新日期**: 2026-07-26
**状态**: ✅ 稳定版

**Made with ❤️ by xiaowulai**
