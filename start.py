"""
快速启动脚本
一键检查环境并启动GUI
"""

import sys
import os
import subprocess
import importlib
from pathlib import Path

# 设置HuggingFace镜像（加速模型下载）
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'


def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"[X] Python版本过低: {version.major}.{version.minor}")
        print("   需要 Python 3.8 或更高版本")
        return False
    print(f"[OK] Python版本: {version.major}.{version.minor}.{version.micro}")
    return True


def check_module(module_name, install_name=None):
    """检查模块是否安装"""
    try:
        importlib.import_module(module_name)
        print(f"[OK] {module_name} 已安装")
        return True
    except ImportError:
        install_name = install_name or module_name
        print(f"[X] {module_name} 未安装")
        print(f"   请运行: pip install {install_name}")
        return False


def check_cuda():
    """检查CUDA是否可用"""
    try:
        import torch
        if torch.cuda.is_available():
            print(f"[OK] CUDA可用: {torch.version.cuda}")
            print(f"   GPU: {torch.cuda.get_device_name(0)}")
            return True
        else:
            print("[!] CUDA不可用，将使用CPU模式（速度很慢）")
            return False
    except ImportError:
        print("[X] PyTorch未安装")
        return False


def main():
    """主函数"""
    print("=" * 60)
    print("开关通断图OCR识别工具 - 环境检查")
    print("=" * 60)
    print()

    # 检查Python版本
    if not check_python_version():
        input("\n按回车键退出...")
        return

    print()

    # 检查核心依赖
    print("检查核心依赖:")
    modules = [
        ("torch", "torch"),
        ("transformers", "transformers"),
        ("PIL", "Pillow"),
        ("fitz", "pymupdf"),
        ("pandas", "pandas"),
        ("openpyxl", "openpyxl"),
    ]

    all_installed = True
    for module_name, install_name in modules:
        if not check_module(module_name, install_name):
            all_installed = False

    print()

    # 检查CUDA
    print("检查GPU支持:")
    has_cuda = check_cuda()

    print()
    print("=" * 60)

    if not all_installed:
        print("[!] 部分依赖未安装")
        print()
        print("请运行以下命令安装依赖:")
        print("   pip install -r requirements.txt")
        print()
        print("或者手动安装PyTorch:")
        print("   CUDA 12.x: pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")
        print("   CUDA 11.8: pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")
        print()

        response = input("是否已安装依赖? (y/n): ")
        if response.lower() != 'y':
            return

    if not has_cuda:
        print("[!] 警告: 未检测到GPU支持")
        print()
        print("Unlimited-OCR需要较强的计算能力，使用CPU会非常慢。")
        print("强烈建议使用NVIDIA GPU（推荐8GB+显存）")
        print()
        print("继续启动...")

    print("[OK] 环境检查通过")
    print()
    print("正在启动GUI...")
    print("=" * 60)
    print()

    # 启动GUI
    try:
        from gui import main as gui_main
        gui_main()
    except Exception as e:
        print(f"[X] 启动失败: {str(e)}")
        print()
        print("请检查:")
        print("1. 所有依赖是否正确安装")
        print("2. 模型是否可以正常下载")
        print("3. 查看日志了解详细错误信息")
        input("\n按回车键退出...")


if __name__ == "__main__":
    main()
