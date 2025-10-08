#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
リリースチェッカー GUI版
config.jsonを読み込み、GUIで設定を編集可能にし、
スキャン実行後にCSVファイルを出力する
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import json
import os
import sys
import threading
from datetime import datetime

# 元のスキャンロジックをインポート
from release_check import scan_with_config, write_csv, fix_encoding_issues


class ReleaseCheckGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("リリースチェッカー")
        self.root.geometry("900x800")
        
        # 設定データ
        self.config = {}
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.config_path = os.path.join(self.script_dir, "config.json")
        
        self.create_widgets()
        self.load_config()
    
    def create_widgets(self):
        # メインフレーム
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # ノートブック（タブ）
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # タブ1: 基本設定
        basic_frame = ttk.Frame(notebook, padding="10")
        notebook.add(basic_frame, text="基本設定")
        
        # 対象ディレクトリ
        ttk.Label(basic_frame, text="対象ディレクトリ:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.root_dir_var = tk.StringVar()
        ttk.Entry(basic_frame, textvariable=self.root_dir_var, width=60).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(basic_frame, text="参照", command=self.browse_root_dir).grid(row=0, column=2, padx=5, pady=5)
        
        # ファイルパターン
        ttk.Label(basic_frame, text="ファイルパターン:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.file_globs_var = tk.StringVar()
        ttk.Entry(basic_frame, textvariable=self.file_globs_var, width=60).grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        
        # 再帰検索
        self.recursive_var = tk.BooleanVar()
        ttk.Checkbutton(basic_frame, text="サブディレクトリも検索", variable=self.recursive_var).grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # 出力ディレクトリ
        ttk.Label(basic_frame, text="出力ディレクトリ:", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.output_dir_var = tk.StringVar()
        ttk.Entry(basic_frame, textvariable=self.output_dir_var, width=60).grid(row=3, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(basic_frame, text="参照", command=self.browse_output_dir).grid(row=3, column=2, padx=5, pady=5)
        
        # CSV エンコード
        ttk.Label(basic_frame, text="CSV エンコード:", font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky=tk.W, pady=5)
        self.csv_encoding_var = tk.StringVar()
        encoding_combo = ttk.Combobox(basic_frame, textvariable=self.csv_encoding_var, 
                                    values=["UTF8 BOM", "UTF8", "Shift_JIS"], 
                                    state="readonly", width=20)
        encoding_combo.grid(row=4, column=1, sticky=tk.W, padx=5, pady=5)
        
        # 機能制御
        ttk.Label(basic_frame, text="機能制御:", font=('Arial', 10, 'bold')).grid(row=5, column=0, sticky=tk.W, pady=5)
        control_frame = ttk.Frame(basic_frame)
        control_frame.grid(row=5, column=1, sticky=tk.W, pady=5)
        
        self.enable_keyword_check_var = tk.BooleanVar()
        ttk.Checkbutton(control_frame, text="キーワードチェック", variable=self.enable_keyword_check_var).pack(side=tk.LEFT, padx=(0, 20))
        
        self.enable_encoding_check_var = tk.BooleanVar()
        ttk.Checkbutton(control_frame, text="エンコードチェック", variable=self.enable_encoding_check_var).pack(side=tk.LEFT)
        
        # タブ2: キーワード設定
        keyword_frame = ttk.Frame(notebook, padding="10")
        notebook.add(keyword_frame, text="キーワード設定")
        
        # キーワード入力
        ttk.Label(keyword_frame, text="チェック対象のキーワード設定:", font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=3, sticky=tk.W, pady=(0, 15))
        
        input_frame = ttk.LabelFrame(keyword_frame, text="新しいキーワードを追加", padding="10")
        input_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        keyword_input_frame = ttk.Frame(input_frame)
        keyword_input_frame.pack(fill=tk.X)
        
        ttk.Label(keyword_input_frame, text="キーワード:", width=12).pack(side=tk.LEFT)
        
        self.keyword_var = tk.StringVar()
        self.keyword_entry = ttk.Entry(keyword_input_frame, textvariable=self.keyword_var, width=20)
        self.keyword_entry.pack(side=tk.LEFT, padx=(5, 10))
        ttk.Button(keyword_input_frame, text="追加", command=self.add_keyword).pack(side=tk.LEFT)
        
        # キーワードリスト表示
        list_frame = ttk.LabelFrame(keyword_frame, text="登録済みキーワード一覧", padding="10")
        list_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        list_container = ttk.Frame(list_frame)
        list_container.pack(fill=tk.BOTH, expand=True)
        
        self.keywords_tree = ttk.Treeview(list_container, columns=('keyword',), show='headings', height=8)
        self.keywords_tree.heading('keyword', text='キーワード', anchor=tk.W)
        self.keywords_tree.column('keyword', width=200, anchor=tk.W)
        
        keywords_scrollbar = ttk.Scrollbar(list_container, orient=tk.VERTICAL, command=self.keywords_tree.yview)
        self.keywords_tree.configure(yscrollcommand=keywords_scrollbar.set)
        
        self.keywords_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        keywords_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 削除ボタン
        button_frame = ttk.Frame(keyword_frame)
        button_frame.grid(row=3, column=0, columnspan=3, sticky=tk.W, pady=(0, 10))
        
        ttk.Button(button_frame, text="選択したキーワードを削除", command=self.remove_keyword).pack(side=tk.LEFT, padx=(0, 10))
        
        # タブ3: エンコード設定
        encoding_frame = ttk.Frame(notebook, padding="10")
        notebook.add(encoding_frame, text="エンコード設定")
        
        # エンコードルール設定
        ttk.Label(encoding_frame, text="フォルダ別エンコードルール:", font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=4, sticky=tk.W, pady=(0, 15))
        
        # 新しいルール追加
        rule_input_frame = ttk.LabelFrame(encoding_frame, text="新しいエンコードルールを追加", padding="10")
        rule_input_frame.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # フォルダパス入力
        folder_frame = ttk.Frame(rule_input_frame)
        folder_frame.grid(row=0, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(folder_frame, text="フォルダパス:", width=12).pack(side=tk.LEFT)
        self.folder_path_var = tk.StringVar()
        ttk.Entry(folder_frame, textvariable=self.folder_path_var, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # エンコード選択
        encoding_frame_inner = ttk.Frame(rule_input_frame)
        encoding_frame_inner.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(encoding_frame_inner, text="エンコード:", width=12).pack(side=tk.LEFT)
        self.encoding_var = tk.StringVar()
        encoding_combo = ttk.Combobox(encoding_frame_inner, textvariable=self.encoding_var, 
                                    values=["utf-8", "utf-8-bom", "shift_jis", "cp932", "euc-jp"], 
                                    state="readonly", width=20)
        encoding_combo.pack(side=tk.LEFT, padx=(5, 10))
        
        ttk.Button(encoding_frame_inner, text="追加", command=self.add_encoding_rule).pack(side=tk.LEFT, padx=(10, 0))
        
        # エンコードルールリスト表示（Treeview）
        columns = ("folder", "encoding")
        self.encoding_tree = ttk.Treeview(encoding_frame, columns=columns, show="tree headings", height=10)
        self.encoding_tree.grid(row=2, column=0, columnspan=4, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # ヘッダーの設定
        self.encoding_tree.heading("#0", text="", anchor=tk.W)
        self.encoding_tree.heading("folder", text="フォルダパス", anchor=tk.W)
        self.encoding_tree.heading("encoding", text="エンコード", anchor=tk.W)
        
        # 列幅の設定
        self.encoding_tree.column("#0", width=0, stretch=False)  # アイコン列を非表示
        self.encoding_tree.column("folder", width=400, anchor=tk.W)
        self.encoding_tree.column("encoding", width=150, anchor=tk.W)
        
        # Treeviewのスタイリング
        style = ttk.Style()
        style.configure("Treeview", rowheight=25)
        style.configure("Treeview.Heading", font=('Arial', 10, 'bold'))
        
        # スクロールバー
        encoding_scrollbar = ttk.Scrollbar(encoding_frame, orient=tk.VERTICAL, command=self.encoding_tree.yview)
        self.encoding_tree.configure(yscrollcommand=encoding_scrollbar.set)
        encoding_scrollbar.grid(row=2, column=4, sticky=(tk.N, tk.S), pady=(0, 10))
        
        # 削除ボタン
        encoding_button_frame = ttk.Frame(encoding_frame)
        encoding_button_frame.grid(row=3, column=0, columnspan=4, sticky=tk.W, pady=(0, 10))
        
        ttk.Button(encoding_button_frame, text="選択したルールを削除", command=self.remove_encoding_rule).pack(side=tk.LEFT, padx=(0, 10))
        
        # 実行ボタン
        exec_frame = ttk.Frame(main_frame)
        exec_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(exec_frame, text="スキャン実行", command=self.run_scan, width=20).pack(side=tk.LEFT, padx=5)
        ttk.Button(exec_frame, text="エンコード変換", command=self.run_encoding_fix, width=20).pack(side=tk.LEFT, padx=5)
        ttk.Button(exec_frame, text="設定を保存", command=self.save_config, width=20).pack(side=tk.LEFT, padx=5)
        
        # 進捗バー
        progress_frame = ttk.Frame(main_frame)
        progress_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(progress_frame, text="進捗状況:").pack(side=tk.LEFT, padx=(0, 10))
        self.progress_bar = ttk.Progressbar(progress_frame, mode='determinate', length=400)
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.progress_label = ttk.Label(progress_frame, text="待機中", width=20)
        self.progress_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # ログ表示
        log_frame = ttk.LabelFrame(main_frame, text="ログ", padding="5")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=8)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # 列の重みを設定
        basic_frame.columnconfigure(1, weight=1)
        keyword_frame.columnconfigure(1, weight=1)
        encoding_frame.columnconfigure(1, weight=1)
    
    def browse_root_dir(self):
        """ルートディレクトリ選択"""
        directory = filedialog.askdirectory()
        if directory:
            self.root_dir_var.set(directory)
    
    def browse_output_dir(self):
        """出力ディレクトリ選択"""
        directory = filedialog.askdirectory()
        if directory:
            self.output_dir_var.set(directory)
    
    def add_keyword(self):
        """キーワードを追加"""
        keyword = self.keyword_var.get().strip()
        if keyword:
            # キーワードを明示的に文字列として扱う
            keyword_str = str(keyword)  # 文字列として保存
            
            # 重複チェック（不可視文字を除去して比較）
            for item in self.keywords_tree.get_children():
                existing_value = str(self.keywords_tree.item(item)["values"][0])
                # 不可視文字を除去して比較
                clean_existing = existing_value.replace('\u200B', '')
                if clean_existing == keyword_str:
                    messagebox.showwarning("重複エラー", "同じキーワードが既に存在します。")
                    return
            
            # Treeviewの数値自動変換を防ぐため、前導零の数字には不可視文字を付加
            if keyword_str.isdigit() and keyword_str.startswith('0'):
                # ゼロ幅スペース（U+200B）を先頭に付加
                display_value = '\u200B' + keyword_str
            else:
                display_value = keyword_str
            
            self.keywords_tree.insert("", tk.END, values=(display_value,), tags=("string_value",))
            self.keyword_var.set("")
            self.log(f"キーワード追加: '{keyword_str}'")
    
    def remove_keyword(self):
        """選択されたキーワードを削除"""
        selection = self.keywords_tree.selection()
        if selection:
            self.keywords_tree.delete(selection[0])
    
    def add_encoding_rule(self):
        """エンコードルールを追加"""
        folder_path = self.folder_path_var.get().strip()
        encoding = self.encoding_var.get()
        if folder_path and encoding:
            # 重複チェック
            for item in self.encoding_tree.get_children():
                if self.encoding_tree.item(item)["values"][0] == folder_path:
                    messagebox.showwarning("重複エラー", "同じフォルダパスが既に存在します。")
                    return
            
            self.encoding_tree.insert("", tk.END, values=(folder_path, encoding))
            self.folder_path_var.set("")
            self.encoding_var.set("")
    
    def remove_encoding_rule(self):
        """選択されたエンコードルールを削除"""
        selection = self.encoding_tree.selection()
        if selection:
            self.encoding_tree.delete(selection[0])
    
    def load_config(self):
        """設定ファイルを読み込み"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                
                # 基本設定の読み込み
                self.root_dir_var.set(self.config.get("root_dir", ""))
                self.file_globs_var.set(", ".join(self.config.get("file_globs", ["*.sql", "*.txt"])))
                self.recursive_var.set(self.config.get("recursive", True))
                self.output_dir_var.set(self.config.get("output_dir", ""))
                
                # CSVエンコードの変換
                csv_encoding = self.config.get("csv_encoding", "utf-8-sig")
                if csv_encoding == "utf-8-sig":
                    self.csv_encoding_var.set("UTF8 BOM")
                elif csv_encoding == "utf-8":
                    self.csv_encoding_var.set("UTF8")
                else:
                    self.csv_encoding_var.set("Shift_JIS")
                
                # 実行制御の読み込み
                self.enable_keyword_check_var.set(self.config.get("enable_keyword_check", True))
                self.enable_encoding_check_var.set(self.config.get("enable_encoding_check", True))
                
                # キーワードの読み込み
                keywords = self.config.get("keywords", [])
                # Treeviewのクリア
                for item in self.keywords_tree.get_children():
                    self.keywords_tree.delete(item)
                # キーワードを確実に文字列として追加
                for keyword in keywords:
                    keyword_str = str(keyword)  # 明示的に文字列変換
                    self.log(f"設定読み込み - キーワード: '{keyword}' -> '{keyword_str}'")
                    
                    # Treeviewの数値自動変換を防ぐため、前導零の数字には不可視文字を付加
                    if keyword_str.isdigit() and keyword_str.startswith('0'):
                        # ゼロ幅スペース（U+200B）を先頭に付加して数値変換を防ぐ
                        display_value = '\u200B' + keyword_str
                    else:
                        display_value = keyword_str
                    
                    self.keywords_tree.insert("", tk.END, values=(display_value,), tags=("string_value",))
                    # 挿入後の確認
                    items = self.keywords_tree.get_children()
                    if items:
                        last_item = items[-1]
                        inserted_value = self.keywords_tree.item(last_item)["values"][0]
                        self.log(f"Treeview挿入確認: '{inserted_value}'")
                
                # エンコードルールの読み込み
                folder_encoding_rules = self.config.get("folder_encoding_rules", {})
                for item in self.encoding_tree.get_children():
                    self.encoding_tree.delete(item)
                for folder, encoding in folder_encoding_rules.items():
                    if folder:  # 空文字列は除外
                        self.encoding_tree.insert("", tk.END, values=(folder, encoding))
                
                self.log("設定ファイルを読み込みました")
            else:
                self.log("設定ファイルが見つかりません。デフォルト設定を使用します。")
                
        except Exception as e:
            error_msg = f"設定読み込みエラー: {e}"
            if "delimiter" in str(e).lower() or "expecting" in str(e).lower():
                error_msg += "\n※設定ファイルの形式に問題があります。数字の値は\"\"で囲んでください。"
            self.log(error_msg)
            messagebox.showerror("エラー", f"設定ファイルの読み込みに失敗しました: {e}\n\n※数字の値（キーワード等）は\"\"で囲んでください。例: \"99101\"")
    
    def save_config(self, show_popup=True):
        """設定をファイルに保存"""
        try:
            # キーワードリストを取得（文字列として保存）
            keywords = []
            for item in self.keywords_tree.get_children():
                values = self.keywords_tree.item(item)["values"]
                # 不可視文字を除去して実際のキーワードを取得
                keyword_value = str(values[0]).replace('\u200B', '')
                keywords.append(keyword_value)
                self.log(f"保存準備 - キーワード: '{keyword_value}'")
            
            # エンコードルールの収集
            folder_encoding_rules = {}
            for item in self.encoding_tree.get_children():
                values = self.encoding_tree.item(item)["values"]
                folder_encoding_rules[values[0]] = values[1]
            
            # 基本設定
            config = {
                "root_dir": self.root_dir_var.get(),
                "file_globs": [glob.strip() for glob in self.file_globs_var.get().split(",") if glob.strip()],
                "recursive": self.recursive_var.get(),
                "output_dir": self.output_dir_var.get(),
                "csv_encoding": self.get_csv_encoding(),
                "enable_keyword_check": self.enable_keyword_check_var.get(),
                "enable_encoding_check": self.enable_encoding_check_var.get(),
                "keywords": keywords,
                "folder_encoding_rules": folder_encoding_rules
            }
            
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            if show_popup:
                messagebox.showinfo("保存完了", "設定ファイルを保存しました。", parent=self.root)
            self.log("設定ファイルを保存しました")
            
        except Exception as e:
            self.log(f"設定保存エラー: {e}")
            messagebox.showerror("エラー", f"設定ファイルの保存に失敗しました: {e}", parent=self.root)
    
    def get_csv_encoding(self):
        """CSV エンコード変換"""
        encoding_map = {
            "UTF8 BOM": "utf-8-sig",
            "UTF8": "utf-8",
            "Shift_JIS": "cp932"
        }
        return encoding_map.get(self.csv_encoding_var.get(), "utf-8-sig")
    
    def run_scan(self):
        """スキャン実行"""
        try:
            # 設定の検証
            if not self.root_dir_var.get():
                messagebox.showerror("エラー", "対象ディレクトリを選択してください。", parent=self.root)
                return
            
            if not os.path.exists(self.root_dir_var.get()):
                messagebox.showerror("エラー", "対象ディレクトリが存在しません。", parent=self.root)
                return
            
            # 設定を保存
            self.save_config(show_popup=False)
            
            # スキャン実行
            self.log("スキャンを開始します...")
            self.reset_progress()
            
            # 別スレッドで実行
            def scan_thread():
                try:
                    self.root.after(0, lambda: self.update_progress(10, "設定準備中..."))
                    
                    # 設定辞書を準備
                    current_config = {
                        "root_dir": self.root_dir_var.get(),
                        "file_globs": [glob.strip() for glob in self.file_globs_var.get().split(",") if glob.strip()],
                        "recursive": self.recursive_var.get(),
                        "output_dir": self.output_dir_var.get(),
                        "csv_encoding": self.get_csv_encoding(),
                        "enable_keyword_check": self.enable_keyword_check_var.get(),
                        "enable_encoding_check": self.enable_encoding_check_var.get(),
                        "keywords": [str(self.keywords_tree.item(item)["values"][0]).replace('\u200B', '') for item in self.keywords_tree.get_children()],
                        "folder_encoding_rules": {self.encoding_tree.item(item)["values"][0]: self.encoding_tree.item(item)["values"][1] for item in self.encoding_tree.get_children()}
                    }
                    
                    self.root.after(0, lambda: self.update_progress(20, "ファイルスキャン中..."))
                    
                    # プログレスコールバック関数
                    def progress_callback(current, total, message=""):
                        if total > 0:
                            progress = 20 + int((current / total) * 60)  # 20-80%の範囲
                            self.root.after(0, lambda: self.update_progress(progress, f"処理中... {current}/{total}"))
                    
                    rows = scan_with_config(current_config, progress_callback)
                    
                    self.root.after(0, lambda: self.update_progress(90, "CSV出力中..."))
                    
                    # CSV出力（应用根目录）
                    csv_filename = f"スキャン結果_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                    csv_path = os.path.join(self.script_dir, csv_filename)
                    
                    write_csv(rows, csv_path, self.get_csv_encoding())
                    
                    self.root.after(0, lambda: self.update_progress(100, "完了"))
                    self.root.after(0, lambda: self.log(f"スキャン完了: {csv_path}"))
                    self.root.after(0, lambda: self.show_completion_dialog("スキャン", csv_path))
                    
                except Exception as e:
                    self.root.after(0, lambda: self.reset_progress())
                    self.root.after(0, lambda: self.log(f"スキャンエラー: {e}"))
                    self.root.after(0, lambda: messagebox.showerror("エラー", f"スキャン中にエラーが発生しました: {e}"))
            
            threading.Thread(target=scan_thread, daemon=True).start()
            
        except Exception as e:
            self.log(f"スキャン実行エラー: {e}")
            messagebox.showerror("エラー", f"スキャン実行中にエラーが発生しました: {e}", parent=self.root)
    
    def center_dialog_on_parent(self, dialog):
        """ダイアログを主窓体の中央に配置するヘルパーメソッド"""
        dialog.update_idletasks()
        
        # 主窓体の位置とサイズを取得
        main_x = self.root.winfo_x()
        main_y = self.root.winfo_y()
        main_width = self.root.winfo_width()
        main_height = self.root.winfo_height()
        
        # ダイアログのサイズを取得
        dialog_width = dialog.winfo_width()
        dialog_height = dialog.winfo_height()
        
        # 主窓体の中央に配置する座標を計算
        x = main_x + (main_width // 2) - (dialog_width // 2)
        y = main_y + (main_height // 2) - (dialog_height // 2)
        
        # 画面外に出ないように調整
        if x < 0:
            x = 0
        if y < 0:
            y = 0
            
        dialog.geometry(f"+{x}+{y}")
    
    def show_completion_dialog(self, operation_name, csv_path):
        """完了ダイアログを表示（CSVを開くボタン付き）"""
        import subprocess
        import platform
        
        # カスタムダイアログを作成
        dialog = tk.Toplevel(self.root)
        dialog.title("完了")
        dialog.geometry("400x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # ダイアログを主窓体の中央に配置
        self.center_dialog_on_parent(dialog)
        
        # メインフレーム
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # アイコンとメッセージ
        message_frame = ttk.Frame(main_frame)
        message_frame.pack(fill=tk.X, pady=(0, 20))
        
        # 成功アイコン（テキストで代用）
        ttk.Label(message_frame, text="✓", font=("Arial", 24), foreground="green").pack(side=tk.LEFT, padx=(0, 10))
        
        # メッセージ
        message_text = f"{operation_name}が完了しました。\n\n結果: {os.path.basename(csv_path)}"
        ttk.Label(message_frame, text=message_text, font=("Arial", 10)).pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # ボタンフレーム
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        def open_csv():
            """CSVファイルを開く"""
            try:
                if platform.system() == "Windows":
                    os.startfile(csv_path)
                elif platform.system() == "Darwin":  # macOS
                    subprocess.run(["open", csv_path])
                else:  # Linux
                    subprocess.run(["xdg-open", csv_path])
            except Exception as e:
                messagebox.showerror("エラー", f"ファイルを開けませんでした: {e}")
        
        def open_folder():
            """フォルダを開く"""
            try:
                folder_path = os.path.dirname(csv_path)
                if platform.system() == "Windows":
                    os.startfile(folder_path)
                elif platform.system() == "Darwin":  # macOS
                    subprocess.run(["open", folder_path])
                else:  # Linux
                    subprocess.run(["xdg-open", folder_path])
            except Exception as e:
                messagebox.showerror("エラー", f"フォルダを開けませんでした: {e}")
        
        # ボタン
        ttk.Button(button_frame, text="CSVを開く", command=open_csv, width=15).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="フォルダを開く", command=open_folder, width=15).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="OK", command=dialog.destroy, width=10).pack(side=tk.RIGHT)
        
        # Enterキーでダイアログを閉じる
        dialog.bind('<Return>', lambda e: dialog.destroy())
        dialog.focus_set()
    
    def run_encoding_fix(self):
        """エンコード変換実行"""
        try:
            # 設定の検証
            if not self.root_dir_var.get():
                messagebox.showerror("エラー", "対象ディレクトリを選択してください。", parent=self.root)
                return
            
            if not os.path.exists(self.root_dir_var.get()):
                messagebox.showerror("エラー", "対象ディレクトリが存在しません。", parent=self.root)
                return
            
            # 設定を保存
            self.save_config(show_popup=False)
            
            # エンコード変換実行
            self.log("エンコード変換を開始します...")
            self.reset_progress()
            
            # 別スレッドで実行
            def fix_thread():
                try:
                    self.root.after(0, lambda: self.update_progress(10, "設定準備中..."))
                    
                    # 設定辞書を準備
                    current_config = {
                        "root_dir": self.root_dir_var.get(),
                        "file_globs": [glob.strip() for glob in self.file_globs_var.get().split(",") if glob.strip()],
                        "recursive": self.recursive_var.get(),
                        "output_dir": self.output_dir_var.get(),
                        "csv_encoding": self.get_csv_encoding(),
                        "enable_keyword_check": self.enable_keyword_check_var.get(),
                        "enable_encoding_check": self.enable_encoding_check_var.get(),
                        "keywords": [str(self.keywords_tree.item(item)["values"][0]).replace('\u200B', '') for item in self.keywords_tree.get_children()],
                        "folder_encoding_rules": {self.encoding_tree.item(item)["values"][0]: self.encoding_tree.item(item)["values"][1] for item in self.encoding_tree.get_children()}
                    }
                    
                    self.root.after(0, lambda: self.update_progress(20, "エンコード変換実行中..."))
                    
                    # プログレスコールバック関数
                    def progress_callback(current, total, message=""):
                        if total > 0:
                            progress = 20 + int((current / total) * 60)  # 20-80%の範囲
                            self.root.after(0, lambda: self.update_progress(progress, f"変換中... {current}/{total}"))
                    
                    results = fix_encoding_issues(current_config, progress_callback)
                    
                    self.root.after(0, lambda: self.update_progress(90, "CSV出力中..."))
                    
                    # CSV出力（应用根目录）
                    csv_filename = f"エンコード変換結果_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                    csv_path = os.path.join(self.script_dir, csv_filename)
                    
                    from release_check import write_fix_csv
                    write_fix_csv(results, csv_path, self.get_csv_encoding())
                    
                    self.root.after(0, lambda: self.update_progress(100, "完了"))
                    self.root.after(0, lambda: self.log(f"エンコード変換完了: {csv_path}"))
                    self.root.after(0, lambda: self.show_completion_dialog("エンコード変換", csv_path))
                    
                except Exception as e:
                    self.root.after(0, lambda: self.reset_progress())
                    self.root.after(0, lambda: self.log(f"エンコード変換エラー: {e}"))
                    self.root.after(0, lambda: messagebox.showerror("エラー", f"エンコード変換中にエラーが発生しました: {e}"))
                    self.root.after(0, lambda: messagebox.showerror("エラー", f"エンコード変換中にエラーが発生しました: {e}"))
            
            threading.Thread(target=fix_thread, daemon=True).start()
            
        except Exception as e:
            self.log(f"エンコード変換実行エラー: {e}")
            messagebox.showerror("エラー", f"エンコード変換実行中にエラーが発生しました: {e}")
    
    def log(self, message):
        """ログメッセージを表示"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_message)
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def update_progress(self, value, text=""):
        """進捗バーとラベルを更新"""
        self.progress_bar['value'] = value
        if text:
            self.progress_label.config(text=text)
        self.root.update_idletasks()
    
    def reset_progress(self):
        """進捗バーをリセット"""
        self.progress_bar['value'] = 0
        self.progress_label.config(text="待機中")
        self.root.update_idletasks()


def main():
    root = tk.Tk()
    app = ReleaseCheckGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()