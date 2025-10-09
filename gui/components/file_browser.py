"""
文件浏览器组件
"""

import tkinter as tk
from tkinter import ttk, filedialog


class FileBrowser:
    """文件浏览器组件"""
    
    def __init__(self, parent, label_text="ファイル選択:", variable=None, browse_type="directory"):
        """
        初始化文件浏览器
        
        Args:
            parent: 父组件
            label_text: 标签文字
            variable: 绑定的StringVar变量
            browse_type: 浏览类型 ("directory" 或 "file")
        """
        self.parent = parent
        self.label_text = label_text
        self.variable = variable or tk.StringVar()
        self.browse_type = browse_type
        self.setup_ui()
    
    def setup_ui(self):
        """设置界面"""
        # 创建框架
        self.frame = ttk.Frame(self.parent)
        
        # 标签
        self.label = ttk.Label(self.frame, text=self.label_text)
        self.label.pack(side=tk.LEFT, padx=(0, 5))
        
        # 输入框
        self.entry = ttk.Entry(self.frame, textvariable=self.variable, width=50)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        # 浏览按钮
        self.browse_button = ttk.Button(self.frame, text="参照", command=self.browse)
        self.browse_button.pack(side=tk.RIGHT)
    
    def browse(self):
        """打开文件/目录选择对话框"""
        if self.browse_type == "directory":
            result = filedialog.askdirectory()
        else:
            result = filedialog.askopenfilename()
        
        if result:
            self.variable.set(result)
    
    def pack(self, **kwargs):
        """包装frame的pack方法"""
        self.frame.pack(**kwargs)
    
    def grid(self, **kwargs):
        """包装frame的grid方法"""
        self.frame.grid(**kwargs)
    
    def get_value(self):
        """获取选择的路径"""
        return self.variable.get()
    
    def set_value(self, value):
        """设置路径值"""
        self.variable.set(value)