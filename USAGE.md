# 使用指南

## 快速开始

### 方式一：使用启动脚本（推荐）

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 安装PyTorch（根据你的CUDA版本）
# CUDA 12.x
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# 3. 运行启动脚本
python start.py
```

启动脚本会自动检查环境并提示缺失的依赖。

### 方式二：直接启动GUI

```bash
python gui.py
```

## 安装详细步骤

### 1. 环境准备

确保你的系统满足以下要求：

- **操作系统**: Windows 10/11, Linux, macOS
- **Python**: 3.8 或更高版本
- **GPU**: NVIDIA GPU，显存 8GB+（推荐）
- **CUDA**: 11.8 或 12.x

### 2. 安装Python

推荐使用Anaconda或Miniconda管理Python环境：

```bash
# 创建新环境
conda create -n ocr python=3.10
conda activate ocr
```

### 3. 安装依赖

```bash
# 安装基础依赖
pip install -r requirements.txt

# 安装PyTorch（CUDA 12.1版本示例）
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

**注意**: PyTorch需要单独安装，且必须与你的CUDA版本匹配。

### 4. 验证安装

```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA: {torch.cuda.is_available()}')"
```

如果输出显示CUDA可用，说明安装成功。

## 使用教程

### 基本使用流程

1. **启动程序**
   ```bash
   python start.py
   ```

2. **加载模型**
   - 点击"加载模型"按钮
   - 等待模型下载和加载（首次约5-10分钟）
   - 加载完成后状态显示"模型已加载 ✓"

3. **选择文件**
   - 点击"选择图片"上传单个或多个图片
   - 或点击"选择PDF"上传PDF文档
   - 支持的文件格式：
     * 图片: JPG, JPEG, PNG, BMP, TIFF
     * 文档: PDF

4. **开始识别**
   - 点击"开始识别"按钮
   - 等待OCR处理完成
   - 进度条显示处理进度

5. **查看结果**
   - "开关状态表"标签页: 结构化表格展示
     * **通**状态: 绿色背景
     * **断**状态: 红色背景
   - "OCR原始文本"标签页: 显示OCR原始识别结果
   - "统计信息"标签页: 显示统计数据

6. **导出数据**
   - 点击"导出Excel"保存为.xlsx格式
   - 或点击"导出CSV"保存为.csv格式

### 开关通断图识别技巧

#### 图片准备建议

1. **分辨率**: 使用300DPI或更高的图片
2. **清晰度**: 确保图片清晰，避免模糊和锯齿
3. **光照**: 光照均匀，避免阴影和反光
4. **角度**: 尽量保持图片水平，避免倾斜

#### OCR结果优化

1. **识别准确率不高时**:
   - 检查原图质量
   - 尝试调整图片大小
   - 使用更高分辨率的原图

2. **识别速度慢时**:
   - 确保使用GPU加速
   - 减小图片尺寸
   - 关闭不必要的后台程序释放显存

3. **显存不足时**:
   - 在config.py中减小IMAGE_SIZE（如从1024改为640）
   - 分批处理大图片
   - 使用CPU模式（不推荐，速度极慢）

### 配置文件说明

编辑 `config.py` 可调整以下参数：

```python
# 模型配置
MODEL_NAME = "baidu/Unlimited-OCR"  # 模型名称或本地路径

# 设备配置
DEVICE = "cuda"  # "cuda" 或 "cpu"

# 图像处理模式
IMAGE_MODE = "gundam"  # "gundam" 或 "base"

# 图像尺寸
BASE_SIZE = 1024
IMAGE_SIZE = 640  # gundam模式建议640

# 是否启用裁剪
CROP_MODE = True

# 最大输出长度
MAX_LENGTH = 32768
```

### 高级功能

#### 本地部署模型

如果网络下载慢，可以先下载模型到本地：

```bash
# 使用huggingface-cli下载
pip install huggingface_hub
huggingface-cli download baidu/Unlimited-OCR --local-dir ./models/Unlimited-OCR
```

然后修改config.py：
```python
MODEL_NAME = "./models/Unlimited-OCR"
```

#### 批量处理

通过编程方式批量处理多个文件：

```python
from ocr_engine import OCREngine
from switch_parser import SwitchParser

# 创建引擎
engine = OCREngine()
engine.load_model()

# 创建解析器
parser = SwitchParser()

# 批量识别
image_files = ["img1.jpg", "img2.jpg", "img3.jpg"]
for img_path in image_files:
    result = engine.infer_single_image(img_path)
    switches = parser.parse_text(result)

    # 导出结果
    parser.to_excel(switches, f"output_{Path(img_path).stem}.xlsx")

# 释放资源
engine.unload_model()
```

#### 使用vLLM加速

对于需要高性能的场景，可以使用vLLM部署：

```bash
# 启动vLLM服务
python -m vllm.entrypoints.openai.api_server \
    --model baidu/Unlimited-OCR \
    --served-model-name Unlimited-OCR \
    --tensor-parallel-size 1 \
    --max-model-len 32768
```

然后通过API调用（见官方文档）。

## 常见问题

### Q1: 模型下载失败

**问题**: 首次运行时下载模型失败

**解决方案**:
1. 检查网络连接
2. 配置镜像源：
   ```bash
   # 设置HuggingFace镜像
   set HF_ENDPOINT=https://hf-mirror.com
   ```
3. 手动下载后放到本地（见上文"本地部署模型"）

### Q2: CUDA out of memory

**问题**: 运行时出现显存不足错误

**解决方案**:
1. 在config.py中减小IMAGE_SIZE：
   ```python
   IMAGE_SIZE = 512  # 从640改为512
   ```
2. 关闭其他占用显存的程序
3. 使用CPU模式（不推荐）

### Q3: 识别速度慢

**问题**: 识别速度很慢

**解决方案**:
1. 确认使用GPU：
   ```bash
   python -c "import torch; print(torch.cuda.is_available())"
   ```
2. 确保CUDA版本与PyTorch匹配
3. 使用gundam模式（速度更快）

### Q4: 识别准确率低

**问题**: OCR识别结果不准确

**解决方案**:
1. 使用更高质量的原图
2. 确保图片清晰、光照均匀
3. 避免图片倾斜，必要时先旋转矫正
4. 可以尝试不同的image_mode参数

### Q5: 开关状态解析错误

**问题**: OCR识别了但开关状态解析不正确

**解决方案**:
1. 查看"OCR原始文本"标签页，确认OCR结果
2. 在config.py中添加自定义关键词：
   ```python
   ON_KEYWORDS = ["通", "ON", ...] + ["你的自定义关键词"]
   OFF_KEYWORDS = ["断", "OFF", ...] + ["你的自定义关键词"]
   ```
3. 联系开发者反馈具体问题

## 性能参考

| 配置 | 图片大小 | 处理时间 | 显存占用 |
|------|---------|---------|---------|
| RTX 3090 (24GB) | 1024x1024 | ~3-5秒 | ~12GB |
| RTX 3080 (10GB) | 640x640 | ~2-3秒 | ~6GB |
| RTX 3060 (12GB) | 640x640 | ~2-4秒 | ~7GB |
| CPU (i7) | 640x640 | ~30-60秒 | ~8GB RAM |

*注: 以上时间为单张图片的参考时间，实际速度取决于硬件和图片复杂度*

## 技术支持

如遇到问题：

1. 查看日志文件获取详细错误信息
2. 检查系统配置是否满足要求
3. 访问项目GitHub提交Issue

---

**祝使用愉快！**
