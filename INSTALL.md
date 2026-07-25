# 安装指南

## 系统要求

- Python 3.8+
- NVIDIA GPU (推荐8GB+显存)
- CUDA 11.8 或 12.x
- 8GB+ RAM

## 安装步骤

### 1. 克隆或下载项目

```bash
cd OCR
```

### 2. 安装Python依赖

```bash
pip install -r requirements.txt
```

### 3. 安装PyTorch

根据你的CUDA版本选择对应命令：

**CUDA 12.1 (推荐)**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

**CUDA 11.8**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### 4. 验证安装

```bash
python test.py
```

### 5. 启动程序

```bash
python start.py
```

## 快速验证

运行以下命令验证安装：

```python
python -c "import torch; print(f'PyTorch: {torch.__version__}, CUDA: {torch.cuda.is_available()}')"
```

应该输出：
```
PyTorch: 2.x.x, CUDA: True
```

## 常见安装问题

### 1. CUDA版本不匹配

错误：`RuntimeError: CUDA error: no kernel image is available`

解决：安装与CUDA版本匹配的PyTorch

### 2. 显存不足

错误：`CUDA out of memory`

解决：在config.py中减小IMAGE_SIZE

### 3. 模型下载慢

解决：配置HuggingFace镜像或手动下载

```bash
# 设置镜像
set HF_ENDPOINT=https://hf-mirror.com
```

## 下一步

安装完成后，请参考 [README.md](README.md) 了解使用方法。
