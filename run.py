"""
简化版启动脚本 - 避免Python版本问题
"""

import sys
import os
from pathlib import Path

# 确保输出编码正确
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 设置HuggingFace镜像（加速模型下载）
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

print("=" * 60)
print("开关通断图OCR识别工具")
print("=" * 60)
print(f"使用镜像: {os.environ.get('HF_ENDPOINT', '官方源')}")
print()
print(f"Python版本: {sys.version}")
print(f"Python路径: {sys.executable}")
print()

# 检查依赖
print("检查依赖...")
missing = []

try:
    import torch
    print(f"  [OK] PyTorch {torch.__version__}")
except ImportError:
    print("  [X] PyTorch 未安装")
    missing.append("torch")

try:
    import transformers
    print(f"  [OK] Transformers {transformers.__version__}")
except ImportError:
    print("  [X] Transformers 未安装")
    missing.append("transformers")

try:
    import fitz
    print("  [OK] PyMuPDF")
except ImportError:
    print("  [X] PyMuPDF 未安装")
    missing.append("fitz")

try:
    import pandas
    print(f"  [OK] Pandas {pandas.__version__}")
except ImportError:
    print("  [X] Pandas 未安装")
    missing.append("pandas")

try:
    import openpyxl
    print(f"  [OK] OpenPyXL {openpyxl.__version__}")
except ImportError:
    print("  [X] OpenPyXL 未安装")
    missing.append("openpyxl")

print()

if missing:
    print(f"[!] 缺少依赖: {', '.join(missing)}")
    print()
    print("请运行以下命令安装:")
    print(f'  "{sys.executable}" -m pip install {" ".join(missing)}')
    print()
    input("按回车键退出...")
    sys.exit(1)

# 检查GPU
if torch.cuda.is_available():
    print(f"[OK] CUDA可用: {torch.version.cuda}")
    print(f"    GPU: {torch.cuda.get_device_name(0)}")
else:
    print("[!] CUDA不可用 - 将使用CPU模式（速度很慢）")
print()

# 启动GUI
print("正在启动GUI...")
print("=" * 60)
print()

try:
    from gui import main as gui_main
    gui_main()
except Exception as e:
    print(f"[X] 启动失败: {e}")
    print()
    import traceback
    traceback.print_exc()
    input("\n按回车键退出...")
