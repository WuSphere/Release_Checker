"""
关键词设置标签页
"""

import tkinter as tk
from tkinter import ttk, messagebox


class KeywordSettingsTab:
    """关键词设置标签页"""
    
    def __init__(self, parent_notebook):
        self.parent = parent_notebook
        self.frame = ttk.Frame(parent_notebook, padding="10")
        
        # 变量
        self.keyword_var = tk.StringVar()
        
        self.setup_ui()
        self.create_widgets()
    
    def setup_ui(self):
        """设置界面"""
        self.parent.add(self.frame, text="キーワード設定")
    
    def create_widgets(self):
        """创建组件"""
        # 标题
        ttk.Label(self.frame, text="チェック対象のキーワード設定:", font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=3, sticky=tk.W, pady=(0, 15))
        
        # 输入框架
        input_frame = ttk.LabelFrame(self.frame, text="新しいキーワードを追加", padding="10")
        input_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        keyword_input_frame = ttk.Frame(input_frame)
        keyword_input_frame.pack(fill=tk.X)
        
        ttk.Label(keyword_input_frame, text="キーワード:", width=12).pack(side=tk.LEFT)
        self.keyword_entry = ttk.Entry(keyword_input_frame, textvariable=self.keyword_var, width=20)
        self.keyword_entry.pack(side=tk.LEFT, padx=(5, 10))
        ttk.Button(keyword_input_frame, text="追加", command=self.add_keyword).pack(side=tk.LEFT)
        
        # 关键词列表框架
        list_frame = ttk.LabelFrame(self.frame, text="登録済みキーワード一覧", padding="10")
        list_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        list_container = ttk.Frame(list_frame)
        list_container.pack(fill=tk.BOTH, expand=True)
        
        # 关键词树形视图
        self.keywords_tree = ttk.Treeview(list_container, columns=('keyword',), show='headings', height=8)
        self.keywords_tree.heading('keyword', text='キーワード', anchor=tk.W)
        self.keywords_tree.column('keyword', width=200, anchor=tk.W)
        
        keywords_scrollbar = ttk.Scrollbar(list_container, orient=tk.VERTICAL, command=self.keywords_tree.yview)
        self.keywords_tree.configure(yscrollcommand=keywords_scrollbar.set)
        
        self.keywords_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        keywords_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 删除按钮
        button_frame = ttk.Frame(self.frame)
        button_frame.grid(row=3, column=0, columnspan=3, sticky=tk.W, pady=(0, 10))
        
        ttk.Button(button_frame, text="選択したキーワードを削除", command=self.remove_keyword).pack(side=tk.LEFT, padx=(0, 10))
        
        # 设置列权重
        self.frame.columnconfigure(1, weight=1)
    
    def add_keyword(self):
        """添加关键词"""
        keyword = self.keyword_var.get().strip()
        if keyword:
            keyword_str = str(keyword)
            
            # 重复检查
            for item in self.keywords_tree.get_children():
                existing_value = str(self.keywords_tree.item(item)["values"][0])
                clean_existing = existing_value.replace('\u200B', '')
                if clean_existing == keyword_str:
                    messagebox.showwarning("重複エラー", "同じキーワードが既に存在します。")
                    return
            
            # 防止数值自动转换
            if keyword_str.isdigit() and keyword_str.startswith('0'):
                display_value = '\u200B' + keyword_str
            else:
                display_value = keyword_str
            
            self.keywords_tree.insert("", tk.END, values=(display_value,), tags=("string_value",))
            self.keyword_var.set("")
    
    def remove_keyword(self):
        """删除选中的关键词"""
        selection = self.keywords_tree.selection()
        if selection:
            self.keywords_tree.delete(selection[0])
    
    def get_keywords(self):
        """获取关键词列表"""
        keywords = []
        for item in self.keywords_tree.get_children():
            values = self.keywords_tree.item(item)["values"]
            keyword_value = str(values[0]).replace('\u200B', '')
            keywords.append(keyword_value)
        return keywords
    
    def set_keywords(self, keywords):
        """设置关键词列表"""
        # 清除现有项目
        for item in self.keywords_tree.get_children():
            self.keywords_tree.delete(item)
        
        # 添加新项目
        for keyword in keywords:
            keyword_str = str(keyword)
            
            if keyword_str.isdigit() and keyword_str.startswith('0'):
                display_value = '\u200B' + keyword_str
            else:
                display_value = keyword_str
            
            self.keywords_tree.insert("", tk.END, values=(display_value,), tags=("string_value",))