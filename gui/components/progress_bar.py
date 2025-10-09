"""
进度显示组件
"""

import tkinter as tk
from tkinter import ttk


class ProgressDisplay:
    """进度显示组件"""
    
    def __init__(self, parent):
        self.parent = parent
        self.setup_ui()
        
    def setup_ui(self):
        """设置界面"""
        # 进度框架
        self.progress_frame = ttk.Frame(self.parent)
        self.progress_frame.pack(fill=tk.X, pady=5)
        
        # 进度标签
        ttk.Label(self.progress_frame, text="进捗状況:").pack(side=tk.LEFT, padx=(0, 10))
        
        # 进度条
        self.progress_bar = ttk.Progressbar(
            self.progress_frame, 
            mode='determinate', 
            length=400
        )
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # 进度文字
        self.progress_label = ttk.Label(self.progress_frame, text="待機中", width=20)
        self.progress_label.pack(side=tk.LEFT, padx=(10, 0))
    
    def update_progress(self, value: int, text: str = ""):
        """更新进度"""
        self.progress_bar['value'] = value
        if text:
            self.progress_label.config(text=text)
        self.parent.update_idletasks()
    
    def reset_progress(self):
        """重置进度"""
        self.progress_bar['value'] = 0
        self.progress_label.config(text="待機中")
        self.parent.update_idletasks()
    
    def set_max_value(self, max_value: int):
        """设置最大值"""
        self.progress_bar['maximum'] = max_value