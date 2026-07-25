"""
GUI主程序
开关通断图OCR识别工具的图形界面
"""

import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
from datetime import datetime

from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE,
    SUPPORTED_IMAGE_FORMATS, SUPPORTED_PDF_FORMATS,
    OUTPUT_DIR
)
from ocr_engine import OCREngine, get_engine, reset_engine
from switch_parser import SwitchParser, SwitchStatus

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class OCRGUI:
    """OCR识别工具GUI类"""

    def __init__(self, root):
        """初始化GUI"""
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")

        # 设置样式
        self.setup_styles()

        # 初始化变量
        self.selected_files = []
        self.ocr_results = []
        self.switch_statuses = []
        self.is_processing = False
        self.engine = None
        self.parser = SwitchParser()

        # 创建界面
        self.create_widgets()

        # 初始化OCR引擎（延迟加载）
        self.status_label.config(text="就绪 - 等待模型加载")

    def setup_styles(self):
        """设置界面样式"""
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # 配置按钮样式
        self.style.configure(
            'Action.TButton',
            font=('Arial', 10, 'bold'),
            padding=10
        )

        # 配置标签样式
        self.style.configure(
            'Title.TLabel',
            font=('Arial', 14, 'bold'),
            padding=5
        )

        self.style.configure(
            'Status.TLabel',
            font=('Arial', 9),
            padding=3
        )

    def create_widgets(self):
        """创建所有界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)

        # ============ 标题 ============
        title_label = ttk.Label(
            main_frame,
            text="开关通断图OCR识别工具",
            style='Title.TLabel'
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 15))

        # ============ 模型状态区 ============
        model_frame = ttk.LabelFrame(main_frame, text="模型状态", padding="10")
        model_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        model_frame.columnconfigure(1, weight=1)

        # 模型加载按钮
        self.load_model_btn = ttk.Button(
            model_frame,
            text="加载模型",
            command=self.load_model,
            style='Action.TButton'
        )
        self.load_model_btn.grid(row=0, column=0, padx=(0, 10))

        # 状态标签
        self.status_label = ttk.Label(
            model_frame,
            text="未加载",
            style='Status.TLabel'
        )
        self.status_label.grid(row=0, column=1, sticky=tk.W, padx=10)

        # GPU信息标签
        self.gpu_label = ttk.Label(
            model_frame,
            text="",
            style='Status.TLabel'
        )
        self.gpu_label.grid(row=0, column=2, sticky=tk.E, padx=(10, 0))

        # ============ 文件选择区 ============
        file_frame = ttk.LabelFrame(main_frame, text="文件选择", padding="10")
        file_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)

        # 选择图片按钮
        self.select_img_btn = ttk.Button(
            file_frame,
            text="选择图片",
            command=self.select_images,
            width=15
        )
        self.select_img_btn.grid(row=0, column=0, padx=(0, 10), pady=5)

        # 选择PDF按钮
        self.select_pdf_btn = ttk.Button(
            file_frame,
            text="选择PDF",
            command=self.select_pdf,
            width=15
        )
        self.select_pdf_btn.grid(row=0, column=1, padx=10, pady=5)

        # 清除选择按钮
        self.clear_btn = ttk.Button(
            file_frame,
            text="清除选择",
            command=self.clear_selection,
            width=15
        )
        self.clear_btn.grid(row=0, column=2, padx=(10, 0), pady=5)

        # 文件列表
        self.file_listbox = tk.Listbox(
            file_frame,
            height=6,
            selectmode=tk.EXTENDED,
            font=('Consolas', 9)
        )
        self.file_listbox.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)

        # 滚动条
        scrollbar = ttk.Scrollbar(file_frame, orient="vertical", command=self.file_listbox.yview)
        scrollbar.grid(row=1, column=3, sticky=(tk.N, tk.S))
        self.file_listbox.configure(yscrollcommand=scrollbar.set)

        # ============ 操作按钮区 ============
        action_frame = ttk.Frame(main_frame)
        action_frame.grid(row=3, column=0, columnspan=3, pady=10)

        # 开始识别按钮
        self.recognize_btn = ttk.Button(
            action_frame,
            text="开始识别",
            command=self.start_recognition,
            style='Action.TButton',
            state='disabled'
        )
        self.recognize_btn.pack(side=tk.LEFT, padx=5)

        # 导出Excel按钮
        self.export_excel_btn = ttk.Button(
            action_frame,
            text="导出Excel",
            command=self.export_excel,
            state='disabled',
            width=15
        )
        self.export_excel_btn.pack(side=tk.LEFT, padx=5)

        # 导出CSV按钮
        self.export_csv_btn = ttk.Button(
            action_frame,
            text="导出CSV",
            command=self.export_csv,
            state='disabled',
            width=15
        )
        self.export_csv_btn.pack(side=tk.LEFT, padx=5)

        # 清空结果按钮
        self.clear_result_btn = ttk.Button(
            action_frame,
            text="清空结果",
            command=self.clear_results,
            width=15
        )
        self.clear_result_btn.pack(side=tk.LEFT, padx=5)

        # ============ 结果展示区 ============
        result_frame = ttk.LabelFrame(main_frame, text="识别结果", padding="10")
        result_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)

        # 创建Notebook（标签页）
        self.notebook = ttk.Notebook(result_frame)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 表格结果页
        table_frame = ttk.Frame(self.notebook, padding="5")
        self.notebook.add(table_frame, text="开关状态表")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        # 创建Treeview
        columns = ("序号", "开关名称", "状态", "原始文本", "置信度")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show='headings',
            height=15
        )

        # 设置列
        self.tree.heading("序号", text="序号")
        self.tree.heading("开关名称", text="开关名称")
        self.tree.heading("状态", text="状态")
        self.tree.heading("原始文本", text="原始文本")
        self.tree.heading("置信度", text="置信度")

        self.tree.column("序号", width=60, anchor="center")
        self.tree.column("开关名称", width=150, anchor="w")
        self.tree.column("状态", width=80, anchor="center")
        self.tree.column("原始文本", width=300, anchor="w")
        self.tree.column("置信度", width=80, anchor="center")

        # 滚动条
        tree_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # OCR原始文本页
        text_frame = ttk.Frame(self.notebook, padding="5")
        self.notebook.add(text_frame, text="OCR原始文本")
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)

        self.raw_text = scrolledtext.ScrolledText(
            text_frame,
            wrap=tk.WORD,
            font=('Consolas', 10),
            height=15
        )
        self.raw_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 统计信息页
        stats_frame = ttk.Frame(self.notebook, padding="5")
        self.notebook.add(stats_frame, text="统计信息")
        stats_frame.columnconfigure(0, weight=1)
        stats_frame.rowconfigure(0, weight=1)

        self.stats_text = scrolledtext.ScrolledText(
            stats_frame,
            wrap=tk.WORD,
            font=('Arial', 11),
            height=15
        )
        self.stats_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # ============ 进度条 ============
        self.progress = ttk.Progressbar(
            main_frame,
            mode='indeterminate'
        )
        self.progress.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))

        # ============ 底部状态栏 ============
        self.status_bar = ttk.Label(
            main_frame,
            text="就绪",
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_bar.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E))

    def load_model(self):
        """加载OCR模型"""
        if self.is_processing:
            messagebox.showwarning("提示", "正在处理中，请稍后再试")
            return

        self.load_model_btn.config(state='disabled')
        self.status_label.config(text="正在加载模型...")
        self.status_bar.config(text="正在加载OCR模型，请稍候...")
        self.progress.start(10)

        # 在新线程中加载模型
        def load_in_thread():
            try:
                self.engine = get_engine()
                success = self.engine.load_model()

                # 更新UI
                self.root.after(0, lambda: self._on_model_loaded(success))
            except Exception as e:
                logger.error(f"模型加载失败: {str(e)}")
                self.root.after(0, lambda: self._on_model_loaded(False, str(e)))

        thread = threading.Thread(target=load_in_thread, daemon=True)
        thread.start()

    def _on_model_loaded(self, success: bool, error_msg: str = ""):
        """模型加载完成回调"""
        self.progress.stop()
        self.load_model_btn.config(state='normal')

        if success:
            self.status_label.config(text="模型已加载 ✓")
            self.recognize_btn.config(state='normal')

            # 显示GPU信息
            if self.engine:
                gpu_info = self.engine.get_gpu_memory_info()
                if "error" not in gpu_info:
                    self.gpu_label.config(
                        text=f"显存: {gpu_info['free']} / {gpu_info['total']}"
                    )
                    logger.info(f"GPU显存: {gpu_info}")

            self.status_bar.config(text="模型加载完成，可以开始识别")
            messagebox.showinfo("成功", "OCR模型加载完成！")
        else:
            self.status_label.config(text="加载失败 ✗")
            self.gpu_label.config(text="")
            error_detail = error_msg or "未知错误"
            self.status_bar.config(text=f"模型加载失败: {error_detail}")
            messagebox.showerror("错误", f"模型加载失败:\n{error_detail}\n\n请检查：\n1. 网络连接\n2. CUDA/GPU配置\n3. 显存是否充足")

    def select_images(self):
        """选择图片文件"""
        filetypes = [
            ("图片文件", " ".join(f"*{ext}" for ext in SUPPORTED_IMAGE_FORMATS)),
            ("所有文件", "*.*")
        ]

        filenames = filedialog.askopenfilenames(
            title="选择图片文件",
            filetypes=filetypes
        )

        if filenames:
            self.selected_files.extend(filenames)
            self._update_file_list()
            self.status_bar.config(text=f"已选择 {len(self.selected_files)} 个文件")

    def select_pdf(self):
        """选择PDF文件"""
        filetypes = [
            ("PDF文件", "*.pdf"),
            ("所有文件", "*.*")
        ]

        filename = filedialog.askopenfilename(
            title="选择PDF文件",
            filetypes=filetypes
        )

        if filename:
            self.selected_files.append(filename)
            self._update_file_list()
            self.status_bar.config(text=f"已选择 {len(self.selected_files)} 个文件")

    def _update_file_list(self):
        """更新文件列表显示"""
        self.file_listbox.delete(0, tk.END)
        for file in self.selected_files:
            filename = Path(file).name
            self.file_listbox.insert(tk.END, filename)

    def clear_selection(self):
        """清除文件选择"""
        self.selected_files.clear()
        self._update_file_list()
        self.status_bar.config(text="已清除选择")

    def clear_results(self):
        """清除识别结果"""
        self.switch_statuses.clear()
        self.ocr_results.clear()

        # 清空表格
        for item in self.tree.get_children():
            self.tree.delete(item)

        # 清空文本
        self.raw_text.delete(1.0, tk.END)
        self.stats_text.delete(1.0, tk.END)

        # 禁用导出按钮
        self.export_excel_btn.config(state='disabled')
        self.export_csv_btn.config(state='disabled')

        self.status_bar.config(text="已清空结果")

    def start_recognition(self):
        """开始OCR识别"""
        if not self.selected_files:
            messagebox.showwarning("提示", "请先选择图片或PDF文件")
            return

        if not self.engine or not self.engine.is_loaded:
            messagebox.showwarning("提示", "请先加载模型")
            return

        if self.is_processing:
            messagebox.showwarning("提示", "正在处理中，请稍候")
            return

        # 在新线程中执行识别
        self.is_processing = True
        self.recognize_btn.config(state='disabled')
        self.progress.start(10)
        self.status_bar.config(text="正在识别...")

        thread = threading.Thread(target=self._recognition_worker, daemon=True)
        thread.start()

    def _recognition_worker(self):
        """识别工作线程"""
        try:
            all_switches = []
            all_raw_texts = []

            for file_path in self.selected_files:
                filename = Path(file_path).name
                self.status_bar.config(text=f"正在识别: {filename}")

                try:
                    # 判断文件类型
                    ext = Path(file_path).suffix.lower()

                    if ext == '.pdf':
                        # PDF识别
                        result_text = self.engine.infer_pdf(
                            pdf_path=file_path,
                            output_path=os.path.join(OUTPUT_DIR, "temp_pdf_results")
                        )
                    else:
                        # 图片识别
                        result_text = self.engine.infer_single_image(
                            image_path=file_path,
                            output_path=os.path.join(OUTPUT_DIR, "temp_image_results")
                        )

                    all_raw_texts.append(f"=== {filename} ===\n{result_text}\n")

                    # 解析开关状态
                    switches = self.parser.parse_text(result_text)
                    all_switches.extend(switches)

                    logger.info(f"{filename}: 识别到 {len(switches)} 个开关")

                except Exception as e:
                    logger.error(f"识别失败 {filename}: {str(e)}")
                    all_raw_texts.append(f"=== {filename} ===\n识别失败: {str(e)}\n")

            # 更新UI
            self.root.after(0, lambda: self._on_recognition_complete(all_switches, all_raw_texts))

        except Exception as e:
            logger.error(f"识别过程出错: {str(e)}")
            self.root.after(0, lambda: self._on_recognition_error(str(e)))

    def _on_recognition_complete(self, switches: list, raw_texts: list):
        """识别完成回调"""
        self.is_processing = False
        self.progress.stop()
        self.recognize_btn.config(state='normal')

        self.switch_statuses = switches
        self.ocr_results = raw_texts

        # 显示表格结果
        self._update_table(switches)

        # 显示原始文本
        self.raw_text.delete(1.0, tk.END)
        self.raw_text.insert(tk.END, "\n".join(raw_texts))

        # 显示统计信息
        self._update_statistics(switches)

        # 启用导出按钮
        if switches:
            self.export_excel_btn.config(state='normal')
            self.export_csv_btn.config(state='normal')

        self.status_bar.config(text=f"识别完成，共 {len(switches)} 个开关")
        messagebox.showinfo("完成", f"识别完成！\n共识别 {len(switches)} 个开关状态")

    def _on_recognition_error(self, error_msg: str):
        """识别错误回调"""
        self.is_processing = False
        self.progress.stop()
        self.recognize_btn.config(state='normal')
        self.status_bar.config(text=f"识别失败: {error_msg}")
        messagebox.showerror("错误", f"识别失败:\n{error_msg}")

    def _update_table(self, switches: list):
        """更新表格显示"""
        # 清空现有内容
        for item in self.tree.get_children():
            self.tree.delete(item)

        # 插入新数据
        for switch in switches:
            # 根据状态设置颜色标签
            status = switch.status
            tags = ()
            if status == "通":
                tags = ('on',)
            elif status == "断":
                tags = ('off',)

            self.tree.insert(
                '',
                tk.END,
                values=(
                    switch.id,
                    switch.name,
                    switch.status,
                    switch.raw_text,
                    switch.confidence
                ),
                tags=tags
            )

        # 配置标签颜色
        self.tree.tag_configure('on', background='#d4edda')  # 浅绿色
        self.tree.tag_configure('off', background='#f8d7da')  # 浅红色

    def _update_statistics(self, switches: list):
        """更新统计信息"""
        stats = self.parser.get_statistics(switches)

        stats_text = f"""
=== 识别统计 ===

总开关数: {stats['总数']}
通状态数: {stats['通']} ({stats['通占比']})
断状态数: {stats['断']} ({stats['断占比']})
未识别数: {stats['未知']}

=== 开关列表 ===

"""
        for idx, switch in enumerate(switches, 1):
            stats_text += f"{idx}. {switch.name}: {switch.status}\n"

        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(tk.END, stats_text)

    def export_excel(self):
        """导出为Excel"""
        if not self.switch_statuses:
            messagebox.showwarning("提示", "没有可导出的数据")
            return

        # 选择保存路径
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_filename = f"开关状态_{timestamp}.xlsx"
        filepath = filedialog.asksaveasfilename(
            title="保存为Excel",
            defaultextension=".xlsx",
            initialfile=default_filename,
            initialdir=OUTPUT_DIR,
            filetypes=[("Excel文件", "*.xlsx"), ("所有文件", "*.*")]
        )

        if filepath:
            try:
                self.parser.to_excel(self.switch_statuses, filepath)
                self.status_bar.config(text=f"已导出: {Path(filepath).name}")
                messagebox.showinfo("成功", f"Excel文件已保存:\n{filepath}")

                # 询问是否打开文件
                if messagebox.askyesno("打开文件", "是否打开刚导出的Excel文件？"):
                    self._open_file(filepath)

            except Exception as e:
                logger.error(f"导出Excel失败: {str(e)}")
                messagebox.showerror("错误", f"导出失败:\n{str(e)}")

    def export_csv(self):
        """导出为CSV"""
        if not self.switch_statuses:
            messagebox.showwarning("提示", "没有可导出的数据")
            return

        # 选择保存路径
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_filename = f"开关状态_{timestamp}.csv"
        filepath = filedialog.asksaveasfilename(
            title="保存为CSV",
            defaultextension=".csv",
            initialfile=default_filename,
            initialdir=OUTPUT_DIR,
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )

        if filepath:
            try:
                self.parser.to_csv(self.switch_statuses, filepath)
                self.status_bar.config(text=f"已导出: {Path(filepath).name}")
                messagebox.showinfo("成功", f"CSV文件已保存:\n{filepath}")

                # 询问是否打开文件
                if messagebox.askyesno("打开文件", "是否打开刚导出的CSV文件？"):
                    self._open_file(filepath)

            except Exception as e:
                logger.error(f"导出CSV失败: {str(e)}")
                messagebox.showerror("错误", f"导出失败:\n{str(e)}")

    def _open_file(self, filepath: str):
        """打开文件"""
        try:
            import platform
            if platform.system() == 'Windows':
                os.startfile(filepath)
            elif platform.system() == 'Darwin':
                os.system(f'open "{filepath}"')
            else:
                os.system(f'xdg-open "{filepath}"')
        except Exception as e:
            logger.error(f"打开文件失败: {str(e)}")


def main():
    """主函数"""
    # 创建主窗口
    root = tk.Tk()

    # 设置DPI感知（Windows）
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass

    # 创建应用
    app = OCRGUI(root)

    # 绑定关闭事件
    def on_closing():
        if app.is_processing:
            if messagebox.askokcancel("确认", "正在处理中，确定要退出吗？"):
                reset_engine()
                root.destroy()
        else:
            reset_engine()
            root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)

    # 启动主循环
    root.mainloop()


if __name__ == "__main__":
    main()
