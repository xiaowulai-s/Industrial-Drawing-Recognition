"""
配置文件
"""

import os

# ============ 模型配置 ============
# 模型名称或本地路径
# 首次使用从HuggingFace下载：baidu/Unlimited-OCR
# 下载到本地后可以改为本地路径，如：./models/Unlimited-OCR
MODEL_NAME = "baidu/Unlimited-OCR"

# 计算设备
DEVICE = "cuda"  # "cuda" 或 "cpu"

# ============ 图像处理配置 ============
# 单张图片模式：gundam（推荐，更适合表格）
# base: base_size=1024, image_size=1024, crop_mode=False
# gundam: base_size=1024, image_size=640, crop_mode=True
IMAGE_MODE = "gundam"

# 基础图像大小
BASE_SIZE = 1024

# 图像大小（gundam模式用640，base模式用1024）
IMAGE_SIZE = 640

# 是否启用裁剪模式
CROP_MODE = True

# 最大输出长度
MAX_LENGTH = 32768

# N-gram去重参数
NO_REPEAT_NGRAM_SIZE = 35
NGRAM_WINDOW = 128  # 单张图片用128，多页用1024

# ============ PDF处理配置 ============
# PDF转图像DPI
PDF_DPI = 300

# PDF使用base模式
PDF_IMAGE_MODE = "base"
PDF_IMAGE_SIZE = 1024
PDF_NGRAM_WINDOW = 1024

# ============ 路径配置 ============
# 项目根目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 模型缓存目录
MODEL_CACHE_DIR = os.path.join(BASE_DIR, "models")

# 默认输出目录
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

# 确保目录存在
os.makedirs(MODEL_CACHE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============ GUI配置 ============
# 窗口大小
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800

# 窗口标题
WINDOW_TITLE = "开关通断图OCR识别工具"

# 支持的图片格式
SUPPORTED_IMAGE_FORMATS = (".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif")

# 支持的PDF格式
SUPPORTED_PDF_FORMATS = (".pdf",)

# ============ 开关状态识别配置 ============
# 通状态关键词
ON_KEYWORDS = ["通", "ON", "合", "合闸", "闭合", "√", "✓", "是", "YES", "1", "↑", "→"]

# 断状态关键词
OFF_KEYWORDS = ["断", "OFF", "分", "分闸", "断开", "×", "✗", "否", "NO", "0", "↓", "←"]

# 未识别关键词
UNKNOWN_KEYWORDS = ["未知", "不明", "-", "—", "None", "N/A"]

# 状态列名
STATUS_COLUMN = "状态"

# ============ 性能配置 ============
# 批处理大小
BATCH_SIZE = 1

# 是否使用混合精度
USE_FP16 = True

# 是否使用内存优化
USE_MEMORY_EFFICIENT = False
