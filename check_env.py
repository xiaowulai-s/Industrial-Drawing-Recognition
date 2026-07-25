#!/usr/bin/env python3
"""
修复Python环境问题
确保使用正确的Python解释器
"""

import sys
import os
from pathlib import Path

print("=" * 60)
print("Python环境检查")
print("=" * 60)
print()

print(f"当前Python: {sys.executable}")
print(f"版本: {sys.version}")
print(f"平台: {sys.platform}")
print()

# 检查常见Python安装位置
python_paths = [
    r"C:\Users\XHTS\AppData\Local\Programs\Python\Python312\python.exe",
    r"C:\Python312\python.exe",
    r"C:\Python311\python.exe",
    r"C:\Python310\python.exe",
    r"C:\Users\XHTS\AppData\Local\Programs\Python\Python311\python.exe",
]

print("检查可用的Python安装:")
found_pythons = []
for path in python_paths:
    if os.path.exists(path):
        print(f"  [OK] {path}")
        found_pythons.append(path)
    else:
        print(f"  [ ] {path} (未找到)")

print()

# 检查当前环境的依赖
print("检查当前环境的依赖:")
try:
    import torch
    print(f"  [OK] PyTorch {torch.__version__}")
except ImportError:
    print("  [X] PyTorch 未安装")

try:
    import transformers
    print(f"  [OK] Transformers {transformers.__version__}")
except ImportError:
    print("  [X] Transformers 未安装")

try:
    import fitz
    print(f"  [OK] PyMuPDF")
except ImportError:
    print("  [X] PyMuPDF 未安装")

try:
    import pandas
    print(f"  [OK] Pandas {pandas.__version__}")
except ImportError:
    print("  [X] Pandas 未安装")

try:
    import openpyxl
    print(f"  [OK] OpenPyXL {openpyxl.__version__}")
except ImportError:
    print("  [X] OpenPyXL 未安装")

print()

# 如果在错误的Python中运行，给出建议
if sys.version_info.major == 3 and sys.version_info.minor == 14:
    print("[!] 警告: 你在使用Python 3.14")
    print("    依赖安装在Python 3.12中")
    print()
    print("解决方案:")
    print("  1. 使用正确的Python启动:")
    print(f'     "{found_pythons[0]}" gui.py')
    print()
    print("  2. 或双击运行: 启动程序.bat")
    print()
    print("  3. 或在命令行中:")
    print('     C:\\Users\\XHTS\\AppData\\Local\\Programs\\Python\\Python312\\python.exe gui.py')

print()
print("=" * 60)
