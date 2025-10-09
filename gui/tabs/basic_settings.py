"""
基本设置标签页
"""

import tkinter as tk
from tkinter import ttk, filedialog


class BasicSettingsTab:
    """基本设置标签页"""
    
    def __init__(self, parent_notebook):
        self.parent = parent_notebook
        self.frame = ttk.Frame(parent_notebook, padding="10")
        
        # 初始化变量
        self.root_dir_var = tk.StringVar()
        self.file_globs_var = tk.StringVar()
        self.recursive_var = tk.BooleanVar()
        self.output_dir_var = tk.StringVar()
        self.csv_encoding_var = tk.StringVar()
        self.enable_keyword_check_var = tk.BooleanVar()
        self.enable_encoding_check_var = tk.BooleanVar()
        
        self.setup_ui()
        self.create_widgets()
    
    def setup_ui(self):
        """设置界面"""
        self.parent.add(self.frame, text="基本設定")
    
    def create_widgets(self):
        """创建组件"""
        # 对象目录
        ttk.Label(self.frame, text="対象ディレクトリ:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(self.frame, textvariable=self.root_dir_var, width=60).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(self.frame, text="参照", command=self.browse_root_dir).grid(row=0, column=2, padx=5, pady=5)
        
        # 文件模式
        ttk.Label(self.frame, text="ファイルパターン:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(self.frame, textvariable=self.file_globs_var, width=60).grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        
        # 递归搜索
        ttk.Checkbutton(self.frame, text="サブディレクトリも検索", variable=self.recursive_var).grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # 输出目录
        ttk.Label(self.frame, text="出力ディレクトリ:", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky=tk.W, pady=5)
        ttk.Entry(self.frame, textvariable=self.output_dir_var, width=60).grid(row=3, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(self.frame, text="参照", command=self.browse_output_dir).grid(row=3, column=2, padx=5, pady=5)
        
        # CSV编码
        ttk.Label(self.frame, text="CSV エンコード:", font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky=tk.W, pady=5)
        encoding_combo = ttk.Combobox(self.frame, textvariable=self.csv_encoding_var, 
                                    values=["UTF8 BOM", "UTF8", "Shift_JIS"], 
                                    state="readonly", width=20)
        encoding_combo.grid(row=4, column=1, sticky=tk.W, padx=5, pady=5)
        
        # 功能控制
        ttk.Label(self.frame, text="機能制御:", font=('Arial', 10, 'bold')).grid(row=5, column=0, sticky=tk.W, pady=5)
        control_frame = ttk.Frame(self.frame)
        control_frame.grid(row=5, column=1, sticky=tk.W, pady=5)
        
        ttk.Checkbutton(control_frame, text="キーワードチェック", variable=self.enable_keyword_check_var).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Checkbutton(control_frame, text="エンコードチェック", variable=self.enable_encoding_check_var).pack(side=tk.LEFT)
        
        # 设置列权重
        self.frame.columnconfigure(1, weight=1)
    
    def browse_root_dir(self):
        """浏览根目录"""
        directory = filedialog.askdirectory()
        if directory:
            self.root_dir_var.set(directory)
    
    def browse_output_dir(self):
        """浏览输出目录"""
        directory = filedialog.askdirectory()
        if directory:
            self.output_dir_var.set(directory)
    
    def get_config(self):
        """获取配置"""
        return {
            "root_dir": self.root_dir_var.get(),
            "file_globs": [glob.strip() for glob in self.file_globs_var.get().split(",") if glob.strip()],
            "recursive": self.recursive_var.get(),
            "output_dir": self.output_dir_var.get(),
            "csv_encoding": self.get_csv_encoding(),
            "enable_keyword_check": self.enable_keyword_check_var.get(),
            "enable_encoding_check": self.enable_encoding_check_var.get()
        }
    
    def set_config(self, config):
        """设置配置"""
        self.root_dir_var.set(config.get("root_dir", ""))
        self.file_globs_var.set(", ".join(config.get("file_globs", ["*.sql", "*.txt"])))
        self.recursive_var.set(config.get("recursive", True))
        self.output_dir_var.set(config.get("output_dir", ""))
        self.enable_keyword_check_var.set(config.get("enable_keyword_check", True))
        self.enable_encoding_check_var.set(config.get("enable_encoding_check", True))
        
        # CSV编码转换
        csv_encoding = config.get("csv_encoding", "utf-8-sig")
        if csv_encoding == "utf-8-sig":
            self.csv_encoding_var.set("UTF8 BOM")
        elif csv_encoding == "utf-8":
            self.csv_encoding_var.set("UTF8")
        else:
            self.csv_encoding_var.set("Shift_JIS")
    
    def get_csv_encoding(self):
        """获取CSV编码"""
        encoding_map = {
            "UTF8 BOM": "utf-8-sig",
            "UTF8": "utf-8",
            "Shift_JIS": "cp932"
        }
        return encoding_map.get(self.csv_encoding_var.get(), "utf-8-sig")