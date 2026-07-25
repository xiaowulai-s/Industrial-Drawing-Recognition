"""
智能安装脚本
根据环境自动选择安装方式
"""

import subprocess
import sys
import platform
import io
from pathlib import Path

# 修复Windows控制台编码问题
if platform.system() == 'Windows':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def check_gpu():
    """检查是否有GPU"""
    try:
        import torch
        return torch.cuda.is_available()
    except:
        pass

    # 尝试其他方式检测
    if platform.system() == 'Windows':
        try:
            result = subprocess.run(['nvidia-smi'], capture_output=True, text=True)
            if result.returncode == 0:
                return True
        except:
            pass

    return False


def get_cuda_version():
    """获取CUDA版本"""
    try:
        result = subprocess.run(['nvcc', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            # 解析版本
            for line in result.stdout.split('\n'):
                if 'release' in line:
                    version = line.split('release')[1].strip().split(',')[0].strip()
                    return version
    except:
        pass

    # 尝试从nvidia-smi获取
    try:
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True)
        if result.returncode == 0:
            for line in result.stdout.split('\n'):
                if 'CUDA Version' in line:
                    version = line.split(':')[1].strip().split(' ')[0]
                    return version
    except:
        pass

    return None


def install_cpu_version():
    """安装CPU版本的PyTorch"""
    print("安装CPU版本PyTorch（用于测试）...")
    print("注意：CPU版本推理速度很慢，仅用于测试")
    print()

    cmd = [
        sys.executable, "-m", "pip", "install",
        "--timeout", "300",
        "torch", "torchvision", "torchaudio",
        "--index-url", "https://download.pytorch.org/whl/cpu"
    ]

    print(f"执行: {' '.join(cmd)}\n")

    result = subprocess.run(cmd)
    return result.returncode == 0


def install_gpu_version():
    """安装GPU版本的PyTorch"""
    print("检测到GPU环境！")

    cuda_version = get_cuda_version()

    if cuda_version:
        print(f"检测到CUDA版本: {cuda_version}")
    else:
        print("无法检测CUDA版本")
        print("支持的版本:")
        print("  - CUDA 12.1: https://download.pytorch.org/whl/cu121")
        print("  - CUDA 11.8: https://download.pytorch.org/whl/cu118")
        print("  - CUDA 12.4: https://download.pytorch.org/whl/cu124")

        # 默认使用12.1
        print("\n默认使用CUDA 12.1")
        cuda_version = "12.1"

    print(f"\n安装PyTorch CUDA {cuda_version}...")

    # 根据CUDA版本选择URL
    cuda_map = {
        "12.1": "cu121",
        "12.4": "cu124",
        "11.8": "cu118",
        "12": "cu121",  # 默认
    }

    cuda_code = cuda_map.get(cuda_version, "cu121")
    pytorch_url = f"https://download.pytorch.org/whl/{cuda_code}"

    cmd = [
        sys.executable, "-m", "pip", "install",
        "--timeout", "600",
        "torch", "torchvision", "torchaudio",
        "--index-url", pytorch_url
    ]

    print(f"执行: {' '.join(cmd)}\n")

    result = subprocess.run(cmd)
    return result.returncode == 0


def install_transformers():
    """安装transformers"""
    print("\n安装transformers...")

    # 使用清华镜像
    cmd = [
        sys.executable, "-m", "pip", "install",
        "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
        "--timeout", "300",
        "transformers", "accelerate"
    ]

    print(f"执行: {' '.join(cmd)}\n")

    result = subprocess.run(cmd)
    return result.returncode == 0


def main():
    """主函数"""
    print("=" * 60)
    print("[*] 智能安装脚本")
    print("=" * 60)
    print()

    # 检查GPU
    print("检查GPU环境...")
    has_gpu = check_gpu()

    if has_gpu:
        print("[OK] 检测到GPU")
        success = install_gpu_version()
    else:
        print("[X] 未检测到GPU")
        print("将安装CPU版本（仅用于测试）")
        print()

        # 自动安装CPU版本，无需询问
        print("自动安装CPU版本...")
        success = install_cpu_version()

    if not success:
        print("\n[X] PyTorch安装失败")
        print("\n尝试使用国内镜像...")
        # 备选方案
        pass

    # 安装transformers
    print()
    tf_success = install_transformers()

    # 总结
    print("\n" + "=" * 60)
    if success and tf_success:
        print("[OK] 所有依赖安装成功！")
        print("=" * 60)
        print("\n验证安装...")
        verify_installation()
    else:
        print("[!] 部分依赖安装失败")
        print("=" * 60)
        print("\n请查看上方的错误信息")
        print("或尝试使用: pip install -r requirements.txt")
        print("或参考 OFFLINE_INSTALL.md 进行离线安装")


def verify_installation():
    """验证安装"""
    try:
        import torch
        print(f"[OK] PyTorch: {torch.__version__}")
        print(f"  CUDA: {torch.cuda.is_available()}")

        import transformers
        print(f"[OK] Transformers: {transformers.__version__}")

        from accelerate import __version__ as acc_version
        print(f"[OK] Accelerate: {acc_version}")

        print("\n[OK] 核心依赖验证通过！")
        print("\n下一步:")
        print("  1. 运行 python test.py 测试功能")
        print("  2. 运行 python start.py 启动GUI")
        print("  3. 运行 python build.py 打包程序")

    except Exception as e:
        print(f"[X] 验证失败: {e}")


if __name__ == "__main__":
    main()
