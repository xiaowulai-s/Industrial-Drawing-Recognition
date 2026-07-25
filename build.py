"""
一键打包脚本
支持PyInstaller和Nuitka两种方式
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import argparse

BASE_DIR = Path(__file__).parent.absolute()


def check_dependencies():
    """检查打包依赖"""
    print("检查打包依赖...")

    # 检查PyInstaller
    try:
        import PyInstaller
        print("✓ PyInstaller已安装")
        has_pyinstaller = True
    except ImportError:
        print("✗ PyInstaller未安装")
        has_pyinstaller = False

    # 检查Nuitka
    try:
        import nuitka
        print("✓ Nuitka已安装")
        has_nuitka = True
    except ImportError:
        print("✗ Nuitka未安装")
        has_nuitka = False

    return has_pyinstaller, has_nuitka


def install_dependencies():
    """安装打包依赖"""
    print("\n是否安装打包依赖? (y/n): ", end="")
    response = input().strip().lower()

    if response == 'y':
        print("\n安装PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)

        print("\n安装Nuitka...")
        subprocess.run([sys.executable, "-m", "pip", "install", "nuitka"], check=True)

        print("\n✓ 依赖安装完成")
    else:
        print("跳过安装")


def clean_build():
    """清理旧的构建文件"""
    print("\n清理旧的构建文件...")

    dirs_to_remove = ['build', 'dist', '__pycache__']
    for dir_name in dirs_to_remove:
        dir_path = BASE_DIR / dir_name
        if dir_path.exists():
            shutil.rmtree(dir_path, ignore_errors=True)
            print(f"  ✓ 删除 {dir_name}/")

    # 删除spec文件
    spec_files = list(BASE_DIR.glob("*.spec"))
    for spec_file in spec_files:
        spec_file.unlink()
        print(f"  ✓ 删除 {spec_file.name}")

    print("✓ 清理完成")


def build_with_pyinstaller(use_spec=False, console=False):
    """
    使用PyInstaller打包

    Args:
        use_spec: 是否使用spec文件
        console: 是否显示控制台窗口
    """
    print("\n" + "="*60)
    print("使用PyInstaller打包")
    print("="*60)

    if use_spec:
        print("\n使用spec文件打包...")
        cmd = ["pyinstaller", "app.spec"]
    else:
        print("\n直接打包...")

        cmd = [
            "pyinstaller",
            "--onefile",  # 打包为单个exe
            "--name", "开关通断图OCR识别工具",
            "--clean",  # 清理临时文件
        ]

        if not console:
            cmd.append("--windowed")  # 不显示控制台窗口
        else:
            cmd.append("--console")  # 显示控制台窗口（调试用）

        # 添加图标
        icon_path = BASE_DIR / "icon.ico"
        if icon_path.exists():
            cmd.extend(["--icon", str(icon_path)])

        # 添加数据文件
        cmd.extend([
            "--add-data", f"config.py;.",
            "--add-data", f"README.md;.",
            "--add-data", f"USAGE.md;.",
            "--add-data", f"INSTALL.md;.",
        ])

        # 添加隐藏导入
        hidden_imports = [
            "transformers", "transformers.models", "transformers.models.auto",
            "einops", "fitz", "pymupdf", "torch", "torch._C", "torch._VF",
            "torch.nn", "torch.nn.functional", "torch.cuda", "torch.cuda.amp",
            "PIL", "PIL.Image", "numpy", "numpy.core", "numpy.core._multiarray_umath",
            "pandas", "pandas.core", "pandas._libs", "openpyxl", "openpyxl.styles",
            "tkinter", "tkinter.ttk", "tkinter.filedialog", "tkinter.messagebox",
            "tkinter.scrolledtext", "psutil", "tqdm", "tqdm.std", "addict", "easydict",
            "logging", "logging.handlers", "json", "re", "dataclasses",
        ]

        for module in hidden_imports:
            cmd.extend(["--hidden-import", module])

        # 排除不需要的模块
        excludes = [
            "matplotlib", "scipy", "sklearn", "notebook", "jupyter",
            "IPython", "setuptools", "pip", "wheel", "pkg_resources",
        ]
        for module in excludes:
            cmd.extend(["--exclude-module", module])

        # 添加主文件
        cmd.append("gui.py")

    print(f"\n执行命令: {' '.join(cmd)}\n")

    try:
        result = subprocess.run(cmd, check=True, capture_output=False)
        print("\n✓ PyInstaller打包成功！")
        print(f"✓ 输出目录: {BASE_DIR / 'dist'}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n✗ 打包失败: {e}")
        return False
    except FileNotFoundError:
        print("\n✗ PyInstaller未安装")
        print("请运行: pip install pyinstaller")
        return False


def build_with_nuitka(console=False, lto=False):
    """
    使用Nuitka打包

    Args:
        console: 是否显示控制台窗口
        lto: 是否启用链接时优化
    """
    print("\n" + "="*60)
    print("使用Nuitka打包")
    print("="*60)

    cmd = [
        sys.executable, "-m", "nuitka",
        "--standalone",  # 独立可执行文件
        "--onefile",  # 打包为单个文件
        "--enable-plugin=tk-inter",  # 启用tkinter插件
        "--output-dir=./dist",
        "--output-filename=开关通断图OCR识别工具.exe",
    ]

    if not console:
        cmd.append("--windows-console-mode=disable")
    else:
        cmd.append("--windows-console-mode=force")

    # 添加图标
    icon_path = BASE_DIR / "icon.ico"
    if icon_path.exists():
        cmd.extend(["--windows-icon-from-ico", str(icon_path)])

    # 包含package
    packages = [
        "transformers", "torch", "fitz", "pymupdf", "einops",
        "addict", "easydict", "PIL", "numpy", "pandas", "openpyxl",
        "psutil", "tqdm", "logging",
    ]
    for pkg in packages:
        cmd.extend(["--include-package", pkg])

    # 包含模块
    modules = ["torch._C", "torch._VF", "torch.nn", "torch.nn.functional",
               "torch.cuda", "torch.cuda.amp"]
    for mod in modules:
        cmd.extend(["--include-module", mod])

    # 包含数据文件
    data_files = [
        ("config.py", "."),
        ("README.md", "."),
        ("USAGE.md", "."),
        ("INSTALL.md", "."),
    ]
    for src, dst in data_files:
        cmd.extend(["--include-data-file", f"{src}={dst}"])

    # 优化选项
    if lto:
        cmd.append("--lto")  # 链接时优化，减小体积
        cmd.append("--lto=yes")

    # Windows特定选项
    cmd.extend([
        "--windows-uac-admin",  # 请求管理员权限（可选）
    ])

    # 添加主文件
    cmd.append("gui.py")

    print(f"\n执行命令: {' '.join(cmd)}\n")

    try:
        result = subprocess.run(cmd, check=True, capture_output=False)
        print("\n✓ Nuitka打包成功！")
        print(f"✓ 输出目录: {BASE_DIR / 'dist'}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n✗ 打包失败: {e}")
        return False
    except FileNotFoundError:
        print("\n✗ Nuitka未安装")
        print("请运行: pip install nuitka")
        return False


def build_all():
    """打包所有目标"""
    print("\n选择打包工具:")
    print("1. PyInstaller (简单快速)")
    print("2. Nuitka (体积小，性能好，推荐)")

    choice = input("\n请输入选项 (1/2): ").strip()

    print("\n是否显示控制台窗口? (y/n, 调试用): ", end="")
    console = input().strip().lower() == 'y'

    if choice == '1':
        # PyInstaller
        print("\n使用PyInstaller打包...")
        success = build_with_pyinstaller(console=console)

        if not success:
            print("\n尝试使用spec文件打包...")
            from build import generate_spec_file
            generate_spec_file()
            success = build_with_pyinstaller(use_spec=True, console=console)

        return success

    elif choice == '2':
        # Nuitka
        print("\n是否启用链接时优化(LTO)? 会使编译时间变长但体积更小 (y/n): ", end="")
        lto = input().strip().lower() == 'y'
        return build_with_nuitka(console=console, lto=lto)

    else:
        print("无效选项")
        return False


def main():
    """主函数"""
    print("=" * 60)
    print("OCR开关识别工具 - 一键打包脚本")
    print("=" * 60)

    # 检查参数
    parser = argparse.ArgumentParser(description="打包OCR识别工具")
    parser.add_argument("--clean", action="store_true", help="清理构建文件")
    parser.add_argument("--build", action="store_true", help="直接打包")
    parser.add_argument("--pyinstaller", action="store_true", help="使用PyInstaller")
    parser.add_argument("--nuitka", action="store_true", help="使用Nuitka")
    parser.add_argument("--console", action="store_true", help="显示控制台窗口")
    args = parser.parse_args()

    # 清理模式
    if args.clean:
        clean_build()
        return

    # 直接打包
    if args.build:
        # 检查依赖
        has_pyi, has_nuitka = check_dependencies()

        if args.pyinstaller:
            if not has_pyi:
                print("PyInstaller未安装，请先: pip install pyinstaller")
                return
            build_with_pyinstaller(console=args.console)
        elif args.nuitka:
            if not has_nuitka:
                print("Nuitka未安装，请先: pip install nuitka")
                return
            build_with_nuitka(console=args.console)
        else:
            # 自动选择
            if has_nuitka:
                build_with_nuitka(console=args.console)
            elif has_pyi:
                build_with_pyinstaller(console=args.console)
            else:
                print("请先安装打包工具: pip install pyinstaller 或 pip install nuitka")
        return

    # 交互模式
    print("\n1. 清理构建文件")
    print("2. 检查依赖")
    print("3. 安装依赖")
    print("4. 打包程序")
    print("5. 查看打包说明")

    choice = input("\n请选择操作 (1-5): ").strip()

    if choice == '1':
        clean_build()
    elif choice == '2':
        check_dependencies()
    elif choice == '3':
        install_dependencies()
    elif choice == '4':
        build_all()
    elif choice == '5':
        os.system("type BUILD.md" if os.name == 'nt' else "cat BUILD.md")
    else:
        print("无效选项")


if __name__ == "__main__":
    main()
