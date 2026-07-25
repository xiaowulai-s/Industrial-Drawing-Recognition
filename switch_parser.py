"""
开关状态解析器
从OCR结果中提取开关状态信息并整理成表格
"""

import re
import pandas as pd
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import logging

from config import ON_KEYWORDS, OFF_KEYWORDS, UNKNOWN_KEYWORDS, STATUS_COLUMN

logger = logging.getLogger(__name__)


@dataclass
class SwitchStatus:
    """开关状态数据类"""
    id: str
    name: str
    status: str  # "通"、"断" 或 "未知"
    raw_text: str
    confidence: float = 1.0

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "序号": self.id,
            "开关名称": self.name,
            STATUS_COLUMN: self.status,
            "原始文本": self.raw_text,
            "置信度": f"{self.confidence:.2%}"
        }


class SwitchParser:
    """开关状态解析器"""

    def __init__(
        self,
        on_keywords: Optional[List[str]] = None,
        off_keywords: Optional[List[str]] = None,
        unknown_keywords: Optional[List[str]] = None
    ):
        """
        初始化解析器

        Args:
            on_keywords: 通状态关键词列表
            off_keywords: 断状态关键词列表
            unknown_keywords: 未知状态关键词列表
        """
        self.on_keywords = on_keywords or ON_KEYWORDS
        self.off_keywords = off_keywords or OFF_KEYWORDS
        self.unknown_keywords = unknown_keywords or UNKNOWN_KEYWORDS

    def parse_text(self, ocr_text: str) -> List[SwitchStatus]:
        """
        从OCR文本中解析开关状态

        Args:
            ocr_text: OCR识别的原始文本

        Returns:
            List[SwitchStatus]: 开关状态列表
        """
        logger.info("开始解析开关状态...")
        logger.debug(f"OCR文本: {ocr_text[:200]}...")  # 只显示前200字符

        switches = []

        # 尝试多种解析策略
        # 1. 表格解析
        table_switches = self._parse_table_format(ocr_text)
        if table_switches:
            switches.extend(table_switches)
            logger.info(f"表格格式解析到 {len(table_switches)} 个开关")

        # 2. 行式解析（如果表格解析失败或数量少）
        if not switches:
            line_switches = self._parse_line_format(ocr_text)
            switches.extend(line_switches)
            logger.info(f"行式格式解析到 {len(line_switches)} 个开关")

        # 3. 混合解析（如果还没识别到）
        if not switches:
            mixed_switches = self._parse_mixed_format(ocr_text)
            switches.extend(mixed_switches)
            logger.info(f"混合格式解析到 {len(mixed_switches)} 个开关")

        # 4. 直接关键词匹配（兜底方案）
        if not switches:
            keyword_switches = self._parse_keyword_match(ocr_text)
            switches.extend(keyword_switches)
            logger.info(f"关键词匹配解析到 {len(keyword_switches)} 个开关")

        logger.info(f"共解析到 {len(switches)} 个开关状态")
        return switches

    def _parse_table_format(self, text: str) -> List[SwitchStatus]:
        """解析表格格式的OCR结果"""
        switches = []
        lines = text.strip().split('\n')
        lines = [line.strip() for line in lines if line.strip()]

        # 跳过标题行
        start_idx = 0
        for i, line in enumerate(lines):
            if any(keyword in line for keyword in ['序号', '编号', '名称', '开关', '状态']):
                start_idx = i + 1
                break

        # 解析每一行
        for idx, line in enumerate(lines[start_idx:], start=1):
            # 尝试匹配多种格式
            # 格式1: 序号 | 名称 | 状态
            # 格式2: 序号 名称 状态
            # 格式3: 1. 开关A 合

            parts = re.split(r'\s+|\t+|[,，|｜\|]', line)
            parts = [p.strip() for p in parts if p.strip()]

            if len(parts) < 2:
                continue

            # 尝试提取序号
            seq_num = str(idx)
            name = ""
            status_text = ""

            # 查找状态
            status_found = False
            for part in parts:
                if self._is_on_status(part):
                    status_text = part
                    status_found = True
                    break
                elif self._is_off_status(part):
                    status_text = part
                    status_found = True
                    break

            if status_found:
                # 提取名称（通常是状态前的部分）
                status_idx = parts.index(status_text)
                if status_idx > 0:
                    name = parts[status_idx - 1]
                elif len(parts) >= 2:
                    name = parts[0]

                # 标准化状态
                status = self._normalize_status(status_text)

                switches.append(SwitchStatus(
                    id=seq_num,
                    name=name,
                    status=status,
                    raw_text=line
                ))

        return switches

    def _parse_line_format(self, text: str) -> List[SwitchStatus]:
        """解析行式格式（每行一个开关状态）"""
        switches = []
        lines = text.strip().split('\n')
        lines = [line.strip() for line in lines if line.strip()]

        for idx, line in enumerate(lines, start=1):
            # 检查是否包含开关状态关键词
            has_status = False
            status_text = ""

            for keyword in self.on_keywords + self.off_keywords:
                if keyword in line:
                    has_status = True
                    status_text = keyword
                    break

            if has_status:
                # 尝试提取名称
                name = self._extract_switch_name(line)

                # 标准化状态
                status = self._normalize_status(status_text)

                switches.append(SwitchStatus(
                    id=str(idx),
                    name=name,
                    status=status,
                    raw_text=line
                ))

        return switches

    def _parse_mixed_format(self, text: str) -> List[SwitchStatus]:
        """解析混合格式（可能包含表格和段落）"""
        switches = []

        # 使用正则表达式匹配可能的开关状态
        # 模式：名称 + 状态关键词
        pattern = r'([^\n]+?)(?:[\s,，]+)({}|{})'.format(
            '|'.join(re.escape(k) for k in self.on_keywords),
            '|'.join(re.escape(k) for k in self.off_keywords)
        )

        matches = re.findall(pattern, text, re.IGNORECASE)

        for idx, (name, status_text) in enumerate(matches, start=1):
            name = name.strip()
            status_text = status_text.strip()

            if name:
                status = self._normalize_status(status_text)
                switches.append(SwitchStatus(
                    id=str(idx),
                    name=name,
                    status=status,
                    raw_text=f"{name} {status_text}"
                ))

        return switches

    def _parse_keyword_match(self, text: str) -> List[SwitchStatus]:
        """纯关键词匹配（兜底方案）"""
        switches = []

        # 查找所有状态关键词出现的位置
        for keyword in self.on_keywords + self.off_keywords:
            # 找到关键词的位置
            start = 0
            while True:
                pos = text.find(keyword, start)
                if pos == -1:
                    break

                # 尝试提取前面的内容作为名称
                before_text = text[max(0, pos-50):pos]
                name = self._extract_switch_name(before_text + keyword)

                status = self._normalize_status(keyword)

                switches.append(SwitchStatus(
                    id=str(len(switches) + 1),
                    name=name,
                    status=status,
                    raw_text=f"...{before_text}{keyword}..."
                ))

                start = pos + 1

        return switches

    def _is_on_status(self, text: str) -> bool:
        """判断是否为通状态"""
        text = text.strip().upper()
        for keyword in self.on_keywords:
            if keyword.upper() in text:
                return True
        return False

    def _is_off_status(self, text: str) -> bool:
        """判断是否为断状态"""
        text = text.strip().upper()
        for keyword in self.off_keywords:
            if keyword.upper() in text:
                return True
        return False

    def _normalize_status(self, status_text: str) -> str:
        """
        标准化状态为"通"或"断"

        Args:
            status_text: 原始状态文本

        Returns:
            str: 标准化状态
        """
        status_text = status_text.strip()

        # 检查是否通状态
        for keyword in self.on_keywords:
            if keyword in status_text:
                return "通"

        # 检查是否断状态
        for keyword in self.off_keywords:
            if keyword in status_text:
                return "断"

        # 检查是否未知
        for keyword in self.unknown_keywords:
            if keyword in status_text:
                return "未知"

        return "未知"

    def _extract_switch_name(self, text: str) -> str:
        """
        从文本中提取开关名称

        Args:
            text: 包含开关名称的文本

        Returns:
            str: 开关名称
        """
        # 去除状态关键词
        cleaned = text
        all_keywords = self.on_keywords + self.off_keywords
        for keyword in all_keywords:
            cleaned = cleaned.replace(keyword, "")

        # 去除序号
        cleaned = re.sub(r'^[\d\.\s、,，]+', '', cleaned)

        # 去除特殊字符
        cleaned = re.sub(r'[\[\]【】\(\)（）\s]+', '', cleaned)

        # 限制长度
        cleaned = cleaned.strip()
        if len(cleaned) > 50:
            cleaned = cleaned[:50]

        return cleaned if cleaned else "未命名"

    def to_dataframe(self, switches: List[SwitchStatus]) -> pd.DataFrame:
        """
        转换为DataFrame

        Args:
            switches: 开关状态列表

        Returns:
            pd.DataFrame: 数据框
        """
        if not switches:
            return pd.DataFrame(columns=["序号", "开关名称", STATUS_COLUMN, "原始文本", "置信度"])

        data = [s.to_dict() for s in switches]
        df = pd.DataFrame(data)
        return df

    def to_excel(self, switches: List[SwitchStatus], output_path: str) -> str:
        """
        导出为Excel文件

        Args:
            switches: 开关状态列表
            output_path: 输出路径

        Returns:
            str: 输出文件路径
        """
        df = self.to_dataframe(switches)

        # 确保有数据
        if df.empty:
            df = pd.DataFrame({
                "序号": ["无数据"],
                "开关名称": ["无数据"],
                STATUS_COLUMN: ["无数据"],
                "原始文本": ["未识别到开关状态"],
                "置信度": ["N/A"]
            })

        # 写入Excel
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='开关状态表')

            # 自动调整列宽
            worksheet = writer.sheets['开关状态表']
            for idx, col in enumerate(df.columns):
                max_length = max(
                    df[col].astype(str).apply(len).max(),
                    len(col)
                )
                worksheet.column_dimensions[
                    worksheet.cell(1, idx + 1).column_letter
                ].width = min(max_length + 2, 50)

        logger.info(f"Excel文件已保存: {output_path}")
        return output_path

    def to_csv(self, switches: List[SwitchStatus], output_path: str) -> str:
        """
        导出为CSV文件

        Args:
            switches: 开关状态列表
            output_path: 输出路径

        Returns:
            str: 输出文件路径
        """
        df = self.to_dataframe(switches)

        # 确保有数据
        if df.empty:
            df = pd.DataFrame({
                "序号": ["无数据"],
                "开关名称": ["无数据"],
                STATUS_COLUMN: ["无数据"],
                "原始文本": ["未识别到开关状态"],
                "置信度": ["N/A"]
            })

        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        logger.info(f"CSV文件已保存: {output_path}")
        return output_path

    def get_statistics(self, switches: List[SwitchStatus]) -> Dict:
        """
        获取统计信息

        Args:
            switches: 开关状态列表

        Returns:
            Dict: 统计信息
        """
        total = len(switches)
        on_count = sum(1 for s in switches if s.status == "通")
        off_count = sum(1 for s in switches if s.status == "断")
        unknown_count = sum(1 for s in switches if s.status == "未知")

        return {
            "总数": total,
            "通": on_count,
            "断": off_count,
            "未知": unknown_count,
            "通占比": f"{on_count/total*100:.1f}%" if total > 0 else "N/A",
            "断占比": f"{off_count/total*100:.1f}%" if total > 0 else "N/A"
        }
