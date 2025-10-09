"""
编码设置标签页
"""

import tkinter as tk
from tkinter import ttk, messagebox


class EncodingSettingsTab:
    """编码设置标签页"""
    
    def __init__(self, parent_notebook):
        self.parent = parent_notebook
        self.frame = ttk.Frame(parent_notebook, padding="10")
        
        # 变量
        self.folder_path_var = tk.StringVar()
        self.encoding_var = tk.StringVar()
        
        self.setup_ui()
        self.create_widgets()
    
    def setup_ui(self):
        """设置界面"""
        self.parent.add(self.frame, text="エンコード設定")
    
    def create_widgets(self):
        """创建组件"""
        # 标题
        ttk.Label(self.frame, text="フォルダ別エンコードルール:", font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=4, sticky=tk.W, pady=(0, 15))
        
        # 新规则输入框架
        rule_input_frame = ttk.LabelFrame(self.frame, text="新しいエンコードルールを追加", padding="10")
        rule_input_frame.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 文件夹路径输入
        folder_frame = ttk.Frame(rule_input_frame)
        folder_frame.grid(row=0, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(folder_frame, text="フォルダパス:", width=12).pack(side=tk.LEFT)
        ttk.Entry(folder_frame, textvariable=self.folder_path_var, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # 编码选择
        encoding_frame_inner = ttk.Frame(rule_input_frame)
        encoding_frame_inner.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(encoding_frame_inner, text="エンコード:", width=12).pack(side=tk.LEFT)
        encoding_combo = ttk.Combobox(encoding_frame_inner, textvariable=self.encoding_var, 
                                    values=["utf-8", "utf-8-bom", "shift_jis", "cp932", "euc-jp"], 
                                    state="readonly", width=20)
        encoding_combo.pack(side=tk.LEFT, padx=(5, 10))
        
        ttk.Button(encoding_frame_inner, text="追加", command=self.add_encoding_rule).pack(side=tk.LEFT, padx=(10, 0))
        
        # 编码规则列表
        columns = ("folder", "encoding")
        self.encoding_tree = ttk.Treeview(self.frame, columns=columns, show="tree headings", height=10)
        self.encoding_tree.grid(row=2, column=0, columnspan=4, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 设置标题
        self.encoding_tree.heading("#0", text="", anchor=tk.W)
        self.encoding_tree.heading("folder", text="フォルダパス", anchor=tk.W)
        self.encoding_tree.heading("encoding", text="エンコード", anchor=tk.W)
        
        # 设置列宽
        self.encoding_tree.column("#0", width=0, stretch=False)
        self.encoding_tree.column("folder", width=400, anchor=tk.W)
        self.encoding_tree.column("encoding", width=150, anchor=tk.W)
        
        # 样式
        style = ttk.Style()
        style.configure("Treeview", rowheight=25)
        style.configure("Treeview.Heading", font=('Arial', 10, 'bold'))
        
        # 滚动条
        encoding_scrollbar = ttk.Scrollbar(self.frame, orient=tk.VERTICAL, command=self.encoding_tree.yview)
        self.encoding_tree.configure(yscrollcommand=encoding_scrollbar.set)
        encoding_scrollbar.grid(row=2, column=4, sticky=(tk.N, tk.S), pady=(0, 10))
        
        # 删除按钮
        encoding_button_frame = ttk.Frame(self.frame)
        encoding_button_frame.grid(row=3, column=0, columnspan=4, sticky=tk.W, pady=(0, 10))
        
        ttk.Button(encoding_button_frame, text="選択したルールを削除", command=self.remove_encoding_rule).pack(side=tk.LEFT, padx=(0, 10))
        
        # 设置列权重
        self.frame.columnconfigure(1, weight=1)
    
    def add_encoding_rule(self):
        """添加编码规则"""
        folder_path = self.folder_path_var.get().strip()
        encoding = self.encoding_var.get()
        if folder_path and encoding:
            # 重复检查
            for item in self.encoding_tree.get_children():
                if self.encoding_tree.item(item)["values"][0] == folder_path:
                    messagebox.showwarning("重複エラー", "同じフォルダパスが既に存在します。")
                    return
            
            self.encoding_tree.insert("", tk.END, values=(folder_path, encoding))
            self.folder_path_var.set("")
            self.encoding_var.set("")
    
    def remove_encoding_rule(self):
        """删除选中的编码规则"""
        selection = self.encoding_tree.selection()
        if selection:
            self.encoding_tree.delete(selection[0])
    
    def get_encoding_rules(self):
        """获取编码规则字典"""
        folder_encoding_rules = {}
        for item in self.encoding_tree.get_children():
            values = self.encoding_tree.item(item)["values"]
            folder_encoding_rules[values[0]] = values[1]
        return folder_encoding_rules
    
    def set_encoding_rules(self, folder_encoding_rules):
        """设置编码规则"""
        # 清除现有项目
        for item in self.encoding_tree.get_children():
            self.encoding_tree.delete(item)
        
        # 添加新项目
        for folder, encoding in folder_encoding_rules.items():
            if folder:  # 排除空字符串
                self.encoding_tree.insert("", tk.END, values=(folder, encoding))