# 离线安装指南

如果网络下载速度慢或无法连接PyPI，可以使用离线安装方式。

## 方法一：使用国内镜像源

### 临时使用清华镜像

```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

### 永久配置镜像

```bash
# Windows
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

# Linux/Mac
mkdir -p ~/.pip
echo "[global]" > ~/.pip/pip.conf
echo "index-url = https://pypi.tuna.tsinghua.edu.cn/simple" >> ~/.pip/pip.conf
```

### 其他国内镜像

- **阿里云**: https://mirrors.aliyun.com/pypi/simple/
- **豆瓣**: https://pypi.douban.com/simple/
- **中国科技大学**: https://pypi.mirrors.ustc.edu.cn/simple/
- **清华大学**: https://pypi.tuna.tsinghua.edu.cn/simple

## 方法二：离线下载wheel文件

### 1. 在有网络的机器上下载

```bash
# 创建下载目录
mkdir offline_packages
cd offline_packages

# 下载所有依赖
pip download -r ../requirements.txt -d . --no-deps

# 下载PyTorch CUDA 12.1版本
pip download torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121 -d .
```

### 2. 复制到目标机器

将`offline_packages`目录复制到目标机器。

### 3. 离线安装

```bash
cd offline_packages
pip install --no-index --find-links=. -r ../requirements.txt

# 安装PyTorch
pip install --no-index --find-links=. torch torchvision torchaudio
```

## 方法三：使用conda（如果可用）

```bash
# 创建环境
conda create -n ocr python=3.10

# 激活环境
conda activate ocr

# 安装PyTorch
conda install pytorch torchvision torchaudio pytorch-cuda=12.1 -c pytorch -c nvidia

# 安装其他依赖
pip install -r requirements.txt
```

## 方法四：手动下载特定版本

### Windows 64位 Python 3.12

访问 [PyPI Simple Index](https://pypi.org/simple/) 手动下载：

**必需包：**
- Pillow: https://pypi.org/project/Pillow/
- openpyxl: https://pypi.org/project/openpyxl/
- pandas: https://pypi.org/project/pandas/
- pymupdf: https://pypi.org/project/PyMuPDF/
- einops: https://pypi.org/project/einops/
- addict: https://pypi.org/project/addict/
- easydict: https://pypi.org/project/easydict/
- psutil: https://pypi.org/project/psutil/
- tqdm: https://pypi.org/project/tqdm/

**深度学习框架：**
- PyTorch CUDA 12.1: https://pytorch.org/
- Transformers: https://pypi.org/project/transformers/
- Accelerate: https://pypi.org/project/accelerate/

## 方法五：使用Docker（推荐Linux用户）

### 构建Docker镜像

```dockerfile
FROM nvidia/cuda:12.1-cudnn8-runtime-ubuntu22.04

# 安装Python
RUN apt-get update && apt-get install -y python3.10 python3-pip
RUN ln -s /usr/bin/python3 /usr/bin/python

# 安装依赖
COPY requirements.txt /app/
WORKDIR /app
RUN pip install --no-cache-dir -r requirements.txt

# 复制代码
COPY . /app/

# 设置环境变量
ENV CUDA_VISIBLE_DEVICES=0

CMD ["python", "gui.py"]
```

### 构建和运行

```bash
# 构建镜像
docker build -t ocr-tool .

# 运行（需要NVIDIA Docker）
docker run --gpus all -it --rm -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix ocr-tool
```

## 快速修复脚本

创建一个`install_fast.py`脚本来自动尝试多种方法：

```python
#!/usr/bin/env python
"""
快速安装脚本 - 自动尝试多种安装方式
"""

import subprocess
import sys
from pathlib import Path

def install_with_mirror(package, mirror="https://pypi.tuna.tsinghua.edu.cn/simple"):
    """使用镜像安装"""
    cmd = [
        sys.executable, "-m", "pip", "install",
        "-i", mirror,
        "--timeout", "300",
        package
    ]
    print(f"正在安装 {package}...")
    result = subprocess.run(cmd)
    return result.returncode == 0

def main():
    print("=" * 60)
    print("离线/慢速网络安装助手")
    print("=" * 60)
    print()

    # 基础依赖（不包括PyTorch）
    basic_packages = [
        "Pillow",
        "openpyxl",
        "pymupdf",
        "einops",
        "addict",
        "easydict",
        "psutil",
        "tqdm",
    ]

    print("步骤1: 安装基础依赖")
    print("-" * 60)

    for package in basic_packages:
        if not install_with_mirror(package):
            print(f"✗ {package} 安装失败")
            response = input("是否继续? (y/n): ")
            if response.lower() != 'y':
                sys.exit(1)

    print("\n✓ 基础依赖安装完成")
    print()

    # PyTorch
    print("步骤2: 安装PyTorch")
    print("-" * 60)
    print("PyTorch需要从PyTorch官方源下载，可能较慢")
    print()

    pytorch_url = "https://download.pytorch.org/whl/cu121"
    packages = ["torch", "torchvision", "torchaudio"]

    for package in packages:
        print(f"正在安装 {package}...")
        cmd = [
            sys.executable, "-m", "pip", "install",
            "--index-url", pytorch_url,
            "--timeout", "600",
            package
        ]
        result = subprocess.run(cmd)
        if result.returncode != 0:
            print(f"✗ {package} 安装失败")
            print("请手动下载安装")

    print("\n步骤3: 安装Transformers")
    print("-" * 60)
    if not install_with_mirror("transformers"):
        print("✗ transformers 安装失败")

    if not install_with_mirror("accelerate"):
        print("✗ accelerate 安装失败")

    print("\n" + "=" * 60)
    print("安装完成!")
    print("=" * 60)
    print("\n请运行 python test.py 验证安装")

if __name__ == "__main__":
    main()
```

保存为`install_fast.py`，然后运行：

```bash
python install_fast.py
```

## 使用代理

如果有代理服务器：

```bash
# 设置代理
set HTTP_PROXY=http://127.0.0.1:7890
set HTTPS_PROXY=http://127.0.0.1:7890

# 然后安装
pip install -r requirements.txt
```

## 检查安装

```bash
# 检查所有包
python -c "
import sys
packages = ['torch', 'transformers', 'PIL', 'fitz', 'pandas', 'openpyxl']
for pkg in packages:
    try:
        __import__(pkg)
        print(f'✓ {pkg}')
    except ImportError:
        print(f'✗ {pkg}')
"
```

## 故障排除

### pip超时

```bash
# 增加超时时间
pip install --default-timeout=300 <package>
```

### SSL错误

```bash
# 临时禁用SSL验证（不推荐）
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org <package>
```

### 权限错误

```bash
# 使用--user参数安装到用户目录
pip install --user <package>

# 或使用虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

## 推荐方案

根据你的网络情况选择：

1. **网络较好**: 直接使用官方源
2. **网络一般**: 使用国内镜像（推荐清华或阿里云）
3. **网络很差**: 离线下载wheel文件
4. **无法联网**: 在有网络的机器上下载，然后复制

---

如果仍有问题，请提供错误信息，我会帮你解决！
