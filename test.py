# 测试脚本 - 验证OCR功能
# 使用前请确保已安装依赖并下载模型


def test_import():
    """测试模块导入"""
    print("测试模块导入...")

    try:
        import torch
        print("[OK] PyTorch")
    except ImportError as e:
        print(f"[X] PyTorch: {e}")
        return False

    try:
        from transformers import AutoModel, AutoTokenizer
        print("[OK] Transformers")
    except ImportError as e:
        print(f"[X] Transformers: {e}")
        return False

    try:
        import fitz
        print("[OK] PyMuPDF")
    except ImportError as e:
        print(f"[X] PyMuPDF: {e}")
        return False

    try:
        import pandas as pd
        print("[OK] Pandas")
    except ImportError as e:
        print(f"[X] Pandas: {e}")
        return False

    return True


def test_gpu():
    """测试GPU"""
    print("\n测试GPU...")

    import torch

    if torch.cuda.is_available():
        print(f"[OK] CUDA可用: {torch.version.cuda}")
        print(f"  GPU: {torch.cuda.get_device_name(0)}")
        print(f"  显存: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
        return True
    else:
        print("[X] CUDA不可用")
        return False


def test_model_loading():
    """测试模型加载"""
    print("\n测试模型加载...")

    from ocr_engine import OCREngine

    engine = OCREngine()
    print(f"模型: {engine.model_name}")
    print(f"设备: {engine.device}")

    print("正在加载模型（首次需要下载）...")
    success = engine.load_model()

    if success:
        print("[OK] 模型加载成功")

        # 测试显存信息
        gpu_info = engine.get_gpu_memory_info()
        print(f"显存信息: {gpu_info}")

        # 卸载模型
        engine.unload_model()
        print("[OK] 模型已卸载")
        return True
    else:
        print("[X] 模型加载失败")
        return False


def test_parser():
    """测试开关解析器"""
    print("\n测试开关状态解析...")

    from switch_parser import SwitchParser

    # 测试文本
    test_text = """
序号    开关名称        状态
1      1号开关        合闸
2      2号开关        分闸
3      3号开关        ON
4      4号开关        OFF
5      5号开关        闭合
6      6号开关        断开
"""

    parser = SwitchParser()
    switches = parser.parse_text(test_text)

    print(f"[OK] 解析到 {len(switches)} 个开关:")
    for switch in switches:
        print(f"  {switch.id}. {switch.name}: {switch.status}")

    # 测试导出
    import os
    from config import OUTPUT_DIR

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    excel_path = os.path.join(OUTPUT_DIR, "test_result.xlsx")
    parser.to_excel(switches, excel_path)
    print(f"[OK] Excel已保存: {excel_path}")

    csv_path = os.path.join(OUTPUT_DIR, "test_result.csv")
    parser.to_csv(switches, csv_path)
    print(f"[OK] CSV已保存: {csv_path}")

    # 测试统计
    stats = parser.get_statistics(switches)
    print(f"\n统计信息:")
    print(f"  总数: {stats['总数']}")
    print(f"  通: {stats['通']} ({stats['通占比']})")
    print(f"  断: {stats['断']} ({stats['断占比']})")

    return True


def main():
    """主函数"""
    print("=" * 60)
    print("开关通断图OCR识别工具 - 功能测试")
    print("=" * 60)
    print()

    # 测试模块导入
    if not test_import():
        print("\n❌ 模块导入失败，请先安装依赖: pip install -r requirements.txt")
        return

    # 测试GPU
    has_gpu = test_gpu()

    if not has_gpu:
        print("\n[!] 警告: 未检测到GPU，测试可能会很慢")

    # 测试模型加载
    print("\n是否测试模型加载? (首次需要下载模型约7GB)")
    response = input("继续? (y/n): ")

    if response.lower() == 'y':
        if not test_model_loading():
            print("\n❌ 模型加载失败")
            return

    # 测试解析器
    print("\n是否测试开关状态解析器?")
    response = input("继续? (y/n): ")

    if response.lower() == 'y':
        test_parser()

    print("\n" + "=" * 60)
    print("测试完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()
