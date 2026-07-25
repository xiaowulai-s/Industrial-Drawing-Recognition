"""
OCR引擎封装模块
基于Unlimited-OCR实现文档解析
"""

import os
import torch
from pathlib import Path
from typing import Optional, List, Union
import logging

from config import (
    MODEL_NAME, DEVICE, IMAGE_MODE, BASE_SIZE, IMAGE_SIZE, CROP_MODE,
    MAX_LENGTH, NO_REPEAT_NGRAM_SIZE, NGRAM_WINDOW,
    PDF_DPI, PDF_IMAGE_MODE, PDF_IMAGE_SIZE, PDF_NGRAM_WINDOW,
    MODEL_CACHE_DIR
)

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class OCREngine:
    """OCR引擎类，封装Unlimited-OCR的调用"""

    def __init__(self, model_name: Optional[str] = None, device: Optional[str] = None):
        """
        初始化OCR引擎

        Args:
            model_name: 模型名称或路径，默认使用配置文件的设置
            device: 计算设备，默认使用配置文件的设置
        """
        self.model_name = model_name or MODEL_NAME
        self.device = device or DEVICE
        self.tokenizer = None
        self.model = None
        self.is_loaded = False

        logger.info(f"初始化OCR引擎: 模型={self.model_name}, 设备={self.device}")

    def load_model(self) -> bool:
        """
        加载模型

        Returns:
            bool: 是否加载成功
        """
        if self.is_loaded:
            logger.info("模型已加载")
            return True

        try:
            from transformers import AutoModel, AutoTokenizer
            import torch

            logger.info(f"正在从 {self.model_name} 加载模型...")

            # 设置环境变量以使用本地缓存
            cache_dir = MODEL_CACHE_DIR if os.path.exists(MODEL_CACHE_DIR) else None

            # 加载tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                trust_remote_code=True,
                cache_dir=cache_dir
            )

            # 加载模型
            dtype = torch.bfloat16 if self.device == "cuda" and torch.cuda.is_bf16_supported() else torch.float16
            if self.device == "cpu":
                dtype = torch.float32

            self.model = AutoModel.from_pretrained(
                self.model_name,
                trust_remote_code=True,
                use_safetensors=True,
                torch_dtype=dtype,
                cache_dir=cache_dir
            )

            # 移动到设备并设置为评估模式
            self.model = self.model.eval()

            if self.device == "cuda":
                self.model = self.model.cuda()
                logger.info("模型已加载到GPU")
            else:
                logger.info("模型已加载到CPU（速度较慢）")

            self.is_loaded = True
            logger.info("模型加载完成")
            return True

        except Exception as e:
            logger.error(f"模型加载失败: {str(e)}")
            logger.error("请检查：")
            logger.error("1. 网络连接是否正常（首次需要下载模型）")
            logger.error("2. PyTorch和CUDA是否正确安装")
            logger.error("3. 显存是否充足（推荐8GB+）")
            self.is_loaded = False
            return False

    def infer_single_image(
        self,
        image_path: str,
        output_path: Optional[str] = None,
        prompt: str = "<image>document parsing.",
        base_size: Optional[int] = None,
        image_size: Optional[int] = None,
        crop_mode: Optional[bool] = None,
        max_length: Optional[int] = None,
        no_repeat_ngram_size: Optional[int] = None,
        ngram_window: Optional[int] = None,
        save_results: bool = True
    ) -> str:
        """
        识别单张图片

        Args:
            image_path: 图片路径
            output_path: 输出目录
            prompt: 提示词
            base_size: 基础图像大小
            image_size: 图像大小
            crop_mode: 是否裁剪
            max_length: 最大输出长度
            no_repeat_ngram_size: N-gram去重大小
            ngram_window: N-gram窗口
            save_results: 是否保存结果

        Returns:
            str: 识别结果文本
        """
        if not self.is_loaded:
            raise RuntimeError("模型未加载，请先调用load_model()")

        try:
            # 设置默认参数
            base_size = base_size or BASE_SIZE
            image_size = image_size or IMAGE_SIZE
            crop_mode = crop_mode if crop_mode is not None else CROP_MODE
            max_length = max_length or MAX_LENGTH
            no_repeat_ngram_size = no_repeat_ngram_size or NO_REPEAT_NGRAM_SIZE
            ngram_window = ngram_window or NGRAM_WINDOW
            output_path = output_path or os.path.join(OUTPUT_DIR, "single_results")

            logger.info(f"正在识别图片: {image_path}")

            # 创建输出目录
            os.makedirs(output_path, exist_ok=True)

            # 调用模型推理
            result = self.model.infer(
                self.tokenizer,
                prompt=prompt,
                image_file=image_path,
                output_path=output_path,
                base_size=base_size,
                image_size=image_size,
                crop_mode=crop_mode,
                max_length=max_length,
                no_repeat_ngram_size=no_repeat_ngram_size,
                ngram_window=ngram_window,
                save_results=save_results
            )

            logger.info(f"图片识别完成: {image_path}")
            return result

        except Exception as e:
            logger.error(f"图片识别失败 {image_path}: {str(e)}")
            raise

    def infer_multi_images(
        self,
        image_paths: List[str],
        output_path: Optional[str] = None,
        prompt: str = "<image>Multi page parsing.",
        image_size: Optional[int] = None,
        max_length: Optional[int] = None,
        no_repeat_ngram_size: Optional[int] = None,
        ngram_window: Optional[int] = None,
        save_results: bool = True
    ) -> str:
        """
        识别多张图片（多页文档）

        Args:
            image_paths: 图片路径列表
            output_path: 输出目录
            prompt: 提示词
            image_size: 图像大小
            max_length: 最大输出长度
            no_repeat_ngram_size: N-gram去重大小
            ngram_window: N-gram窗口
            save_results: 是否保存结果

        Returns:
            str: 识别结果文本
        """
        if not self.is_loaded:
            raise RuntimeError("模型未加载，请先调用load_model()")

        try:
            # 设置默认参数
            image_size = image_size or PDF_IMAGE_SIZE
            max_length = max_length or MAX_LENGTH
            no_repeat_ngram_size = no_repeat_ngram_size or NO_REPEAT_NGRAM_SIZE
            ngram_window = ngram_window or PDF_NGRAM_WINDOW
            output_path = output_path or os.path.join(OUTPUT_DIR, "multi_results")

            logger.info(f"正在识别多页文档，共 {len(image_paths)} 页")

            # 创建输出目录
            os.makedirs(output_path, exist_ok=True)

            # 调用模型推理
            result = self.model.infer_multi(
                self.tokenizer,
                prompt=prompt,
                image_files=image_paths,
                output_path=output_path,
                image_size=image_size,
                max_length=max_length,
                no_repeat_ngram_size=no_repeat_ngram_size,
                ngram_window=ngram_window,
                save_results=save_results
            )

            logger.info(f"多页文档识别完成，共 {len(image_paths)} 页")
            return result

        except Exception as e:
            logger.error(f"多页文档识别失败: {str(e)}")
            raise

    def infer_pdf(
        self,
        pdf_path: str,
        output_path: Optional[str] = None,
        dpi: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        识别PDF文档

        Args:
            pdf_path: PDF文件路径
            output_path: 输出目录
            dpi: PDF转图像的DPI
            **kwargs: 其他参数传递给infer_multi_images

        Returns:
            str: 识别结果文本
        """
        try:
            import fitz  # PyMuPDF
            import tempfile

            dpi = dpi or PDF_DPI
            output_path = output_path or os.path.join(OUTPUT_DIR, "pdf_results")

            logger.info(f"正在处理PDF: {pdf_path}")

            # 打开PDF
            doc = fitz.open(pdf_path)
            page_count = len(doc)
            logger.info(f"PDF共 {page_count} 页")

            # 转换为图像
            mat = fitz.Matrix(dpi / 72, dpi / 72)
            image_paths = []

            with tempfile.TemporaryDirectory(prefix="ocr_pdf_") as tmp_dir:
                for i, page in enumerate(doc):
                    image_path = os.path.join(tmp_dir, f"page_{i+1:04d}.png")
                    page.get_pixmap(matrix=mat).save(image_path)
                    image_paths.append(image_path)
                    logger.info(f"已转换第 {i+1}/{page_count} 页为图像")

                doc.close()

                # 调用多图像识别
                result = self.infer_multi_images(
                    image_paths=image_paths,
                    output_path=output_path,
                    **kwargs
                )

            return result

        except ImportError:
            logger.error("请先安装PyMuPDF: pip install pymupdf")
            raise
        except Exception as e:
            logger.error(f"PDF识别失败 {pdf_path}: {str(e)}")
            raise

    def is_gpu_available(self) -> bool:
        """检查GPU是否可用"""
        if self.device == "cuda":
            return torch.cuda.is_available()
        return False

    def get_gpu_memory_info(self) -> dict:
        """获取GPU显存信息"""
        if torch.cuda.is_available():
            total = torch.cuda.get_device_properties(0).total_memory / 1024**3
            allocated = torch.cuda.memory_allocated(0) / 1024**3
            reserved = torch.cuda.memory_reserved(0) / 1024**3
            return {
                "total": f"{total:.2f} GB",
                "allocated": f"{allocated:.2f} GB",
                "reserved": f"{reserved:.2f} GB",
                "free": f"{total - reserved:.2f} GB"
            }
        return {"error": "GPU不可用"}

    def unload_model(self):
        """卸载模型释放显存"""
        if self.model is not None:
            del self.model
            self.model = None

        if self.tokenizer is not None:
            del self.tokenizer
            self.tokenizer = None

        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        self.is_loaded = False
        logger.info("模型已卸载")

    def __enter__(self):
        """上下文管理器入口"""
        self.load_model()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.unload_model()


# 全局引擎实例（懒加载）
_engine_instance = None


def get_engine() -> OCREngine:
    """获取全局OCR引擎实例（单例模式）"""
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = OCREngine()
    return _engine_instance


def reset_engine():
    """重置全局引擎实例"""
    global _engine_instance
    if _engine_instance is not None:
        _engine_instance.unload_model()
    _engine_instance = None
