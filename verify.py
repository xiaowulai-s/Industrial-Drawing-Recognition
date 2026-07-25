"""
快速验证脚本 - 检查所有功能
"""

import sys
import os
import io

# 修复Windows编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 设置HuggingFace镜像
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

print("="*60)
print("OCR开关识别工具 - 安装验证")
print("="*60)
print()

# 1. 检查Python版本
print(f"[OK] Python {sys.version}")
print()

# 2. 检查核心依赖
print("检查依赖...")
deps = {
    "PyTorch": "torch",
    "Transformers": "transformers",
    "PyMuPDF": "fitz",
    "Pandas": "pandas",
    "OpenPyXL": "openpyxl",
    "Pillow": "PIL",
}

for name, module in deps.items():
    try:
        __import__(module)
        print(f"  [OK] {name}")
    except ImportError:
        print(f"  [X] {name} - 未安装")

print()

# 3. 检查GPU
import torch
if torch.cuda.is_available():
    print(f"[OK] CUDA可用: {torch.version.cuda}")
    print(f"    GPU: {torch.cuda.get_device_name(0)}")
    gpu_mem = torch.cuda.get_device_properties(0).total_memory / 1024**3
    print(f"    显存: {gpu_mem:.2f} GB")
else:
    print("[!] CUDA不可用 - 将使用CPU模式（速度很慢）")

print()

# 4. 检查项目模块
print("检查项目模块...")
try:
    from config import MODEL_NAME, DEVICE, IMAGE_SIZE
    print(f"  [OK] config.py")
    print(f"    模型: {MODEL_NAME}")
    print(f"    设备: {DEVICE}")
    print(f"    图像尺寸: {IMAGE_SIZE}")
except Exception as e:
    print(f"  [X] config.py: {e}")

try:
    from ocr_engine import OCREngine
    print(f"  [OK] ocr_engine.py")
except Exception as e:
    print(f"  [X] ocr_engine.py: {e}")

try:
    from switch_parser import SwitchParser
    print(f"  [OK] switch_parser.py")
except Exception as e:
    print(f"  [X] switch_parser.py: {e}")

try:
    from gui import OCRGUI
    print(f"  [OK] gui.py")
except Exception as e:
    print(f"  [X] gui.py: {e}")

print()

# 5. 测试解析器
print("测试开关解析器...")
try:
    from switch_parser import SwitchParser

    test_text = """序号    开关名称        状态
1      1号开关        合闸
2      2号开关        分闸
3      3号开关        ON
4      4号开关        OFF
5      5号开关        闭合
6      6号开关        断开"""

    parser = SwitchParser()
    switches = parser.parse_text(test_text)

    print(f"  [OK] 成功解析 {len(switches)} 个开关")
    for s in switches:
        print(f"    {s.id}. {s.name}: {s.status}")

    stats = parser.get_statistics(switches)
    print(f"  统计: 总数={stats['总数']}, 通={stats['通']}, 断={stats['断']}")
except Exception as e:
    print(f"  [X] 解析器测试失败: {e}")
    import traceback
    traceback.print_exc()

print()

# 6. 测试导出功能
print("测试导出功能...")
try:
    import os
    from config import OUTPUT_DIR
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    test_output = os.path.join(OUTPUT_DIR, "test_export.xlsx")
    parser.to_excel(switches, test_output)
    print(f"  [OK] Excel导出: {test_output}")

    test_csv = os.path.join(OUTPUT_DIR, "test_export.csv")
    parser.to_csv(switches, test_csv)
    print(f"  [OK] CSV导出: {test_csv}")
except Exception as e:
    print(f"  [X] 导出测试失败: {e}")

print()
print("="*60)
print("[OK] 验证完成!")
print("="*60)
print()
print("下一步:")
print("  1. 运行 python start.py 启动程序")
print("  2. 或在代码中导入使用:")
print()
print("     from ocr_engine import OCREngine")
print("     from switch_parser import SwitchParser")
print()
print("     engine = OCREngine()")
print("     engine.load_model()")
print("     result = engine.infer_single_image('your_image.jpg')")
print("     switches = parser.parse_text(result)")
print()
