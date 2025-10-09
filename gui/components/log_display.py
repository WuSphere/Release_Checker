"""
日志显示组件
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
from datetime import datetime


class LogDisplay:
    """日志显示组件"""
    
    def __init__(self, parent, height: int = 8):
        self.parent = parent
        self.height = height
        self.setup_ui()
        
    def setup_ui(self):
        """设置界面"""
        # 日志框架
        self.log_frame = ttk.LabelFrame(self.parent, text="ログ", padding="5")
        self.log_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        # 日志文本区域
        self.log_text = scrolledtext.ScrolledText(
            self.log_frame, 
            height=self.height,
            wrap=tk.WORD
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
    
    def log(self, message: str, level: str = "INFO"):
        """添加日志消息"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{timestamp}] [{level}] {message}\n"
        
        self.log_text.insert(tk.END, log_message)
        self.log_text.see(tk.END)
        self.parent.update_idletasks()
    
    def log_info(self, message: str):
        """添加信息日志"""
        self.log(message, "INFO")
    
    def log_warning(self, message: str):
        """添加警告日志"""
        self.log(message, "WARNING")
    
    def log_error(self, message: str):
        """添加错误日志"""
        self.log(message, "ERROR")
    
    def clear_log(self):
        """清空日志"""
        self.log_text.delete(1.0, tk.END)
    
    def get_log_content(self) -> str:
        """获取日志内容"""
        return self.log_text.get(1.0, tk.END)