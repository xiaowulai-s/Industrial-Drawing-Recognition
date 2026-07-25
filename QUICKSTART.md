# 快速开始指南

## 🎯 5分钟快速体验

### 前提条件

- [x] Python 3.8+ 已安装 ✅
- [ ] PyTorch 安装中... ⏳
- [ ] Transformers 待安装 ⏸️
- [ ] 模型文件 待下载 ⏸️

### 完成安装后

#### 第一步：验证安装

```bash
python test.py
```

这会检查所有依赖并测试解析器功能。

#### 第二步：启动程序

```bash
python start.py
```

或直接启动：

```bash
python gui.py
```

#### 第三步：第一次使用

1. **加载模型**（首次需要5-10分钟下载）
   - 点击"加载模型"按钮
   - 等待从HuggingFace下载模型（约7GB）

2. **准备测试图片**
   - 准备一张开关通断图的照片
   - 建议300DPI以上，清晰明亮

3. **开始识别**
   - 点击"选择图片"上传
   - 点击"开始识别"
   - 等待处理完成

4. **导出结果**
   - 查看表格中的识别结果
   - 点击"导出Excel"保存

## 🎨 GUI界面预览

```
╔═══════════════════════════════════════════════════════╗
║      开关通断图OCR识别工具                            ║
╠═══════════════════════════════════════════════════════╣
║ [模型状态]                                             ║
║  [加载模型]  模型已加载 ✓    显存: 10.2GB / 12.0GB  ║
╠═══════════════════════════════════════════════════════╣
║ [文件选择]                                             ║
║  [选择图片] [选择PDF] [清除选择]                       ║
║  ┌─────────────────────────────────────┐              ║
║  │ 开关图1.jpg                          │              ║
║  │ 开关图2.jpg                          │              ║
║  └─────────────────────────────────────┘              ║
╠═══════════════════════════════════════════════════════╣
║ [操作按钮]                                             ║
║  [开始识别] [导出Excel] [导出CSV] [清空结果]          ║
╠═══════════════════════════════════════════════════════╣
║ [识别结果]                                             ║
║  ┌──────────┬────────┬──────┬──────────────────┐     ║
║  │ 序号     │开关名称│ 状态 │ 原始文本         │     ║
║  ├──────────┼────────┼──────┼──────────────────┤     ║
║  │ 1        │1号开关 │ 通   │ 1号开关 合闸     │     ║
║  │ 2        │2号开关 │ 断   │ 2号开关 分闸     │     ║
║  │ 3        │3号开关 │ 通   │ 3号开关 ON       │     ║
║  └──────────┴────────┴──────┴──────────────────┘     ║
║                                                       ║
║  [开关状态表] [OCR原始文本] [统计信息]                 ║
╠═══════════════════════════════════════════════════════╣
║ 状态: 就绪                                            ║
╚═══════════════════════════════════════════════════════╝
```

## 📝 使用示例

### 示例1：识别单张图片

```python
# 代码示例
from ocr_engine import OCREngine
from switch_parser import SwitchParser

# 创建引擎
engine = OCREngine()
engine.load_model()

# 识别图片
result = engine.infer_single_image("switch.jpg")

# 解析结果
parser = SwitchParser()
switches = parser.parse_text(result)

# 查看结果
for switch in switches:
    print(f"{switch.name}: {switch.status}")

# 导出Excel
parser.to_excel(switches, "result.xlsx")
```

### 示例2：识别PDF文档

```python
# 识别PDF
result = engine.infer_pdf("switches.pdf")

# 解析所有页面
switches = parser.parse_text(result)

# 导出
parser.to_excel(switches, "switches.xlsx")
```

## 🎯 支持的开关状态表述

程序可以识别以下各种表达方式：

| 通状态 | 断状态 |
|--------|--------|
| 通 | 断 |
| ON | OFF |
| 合 | 分 |
| 合闸 | 分闸 |
| 闭合 | 断开 |
| √ | × |
| ✓ | ✗ |
| 是 | 否 |
| YES | NO |
| 1 | 0 |
| ↑ | ↓ |
| → | ← |

## ⚙️ 配置调整

编辑 `config.py` 可以调整：

```python
# 图像处理
IMAGE_SIZE = 640  # 减小可降低显存需求
CROP_MODE = True  # 裁剪模式

# 设备
DEVICE = "cuda"  # 或 "cpu"

# 开关状态关键词
ON_KEYWORDS = ["通", "ON", "合", "合闸", "闭合", "√", "✓", ...]
OFF_KEYWORDS = ["断", "OFF", "分", "分闸", "断开", "×", "✗", ...]
```

## 🐛 常见问题

### 1. 模型下载失败

**解决方案：**
```bash
# 使用HuggingFace镜像
set HF_ENDPOINT=https://hf-mirror.com
python gui.py
```

### 2. CUDA out of memory

**解决方案：**
```python
# 在config.py中减小图像尺寸
IMAGE_SIZE = 512  # 从640改为512
```

### 3. 识别速度慢

**原因：** 使用CPU模式或图片太大

**解决：**
- 确认使用GPU：`python -c "import torch; print(torch.cuda.is_available())"`
- 减小图片尺寸
- 使用gundam模式（更快）

### 4. 识别准确率低

**改善方法：**
- 使用300DPI以上清晰图片
- 确保光照均匀
- 避免倾斜

## 📦 打包独立程序

### 快速打包

```bash
# 安装PyInstaller
pip install pyinstaller

# 一键打包
pyinstaller --onefile --windowed gui.py
```

### 高级打包

```bash
# 使用我们的打包脚本
python build.py

# 或使用Nuitka（推荐）
pip install nuitka
python -m nuitka --standalone --onefile --enable-plugin=tk-inter gui.py
```

详细说明请参考 [BUILD.md](d:\Demo\OCR\BUILD.md:1)。

## 🚀 性能优化

### 1. 使用GPU

```bash
# 检查GPU
python -c "import torch; print(torch.cuda.is_available())"

# 如果没有GPU，在有GPU的机器上重新运行 install.py
```

### 2. 调整图像尺寸

```python
# config.py
IMAGE_SIZE = 640  # 推荐值，平衡速度和精度

# 快速模式（显存不足时）
IMAGE_SIZE = 512

# 高质量模式（显存充足时）
IMAGE_SIZE = 1024
```

### 3. 使用缓存

模型会自动缓存到本地，第二次启动更快。

## 📚 更多资源

- **详细文档**: [USAGE.md](d:\Demo\OCR\USAGE.md:1)
- **安装帮助**: [INSTALL.md](d:\Demo\OCR\INSTALL.md:1)
- **打包指南**: [BUILD.md](d:\Demo\OCR\BUILD.md:1)
- **离线安装**: [OFFLINE_INSTALL.md](d:\Demo\OCR\OFFLINE_INSTALL.md:1)

## 💡 提示

### 首次运行建议

1. 先测试 [test.py](d:\Demo\OCR\test.py:1) 验证安装
2. 使用小图片测试（<1MB）
3. 检查GPU是否可用
4. 查看日志了解详细信息

### 批量处理

可以在代码中批量处理多个文件：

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

**准备好了吗？等待PyTorch安装完成后就可以开始使用了！** 🎉

如有问题，查看其他文档或运行 `python test.py` 诊断。
