"""
ファイル名編集タブモジュール
ファイル名の一括変更機能を提供（簡素化版）
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import re
import fnmatch
import csv
import threading
import subprocess
import platform
from datetime import datetime
from typing import List, Dict, Any, Optional
from utils.app_paths import get_csv_output_path


class FilenameEditorTab:
    """ファイル名編集タブクラス"""
    
    def __init__(self, parent, initial_directory: str = "", log_callback=None, progress_callback=None, parent_window=None):
        self.parent = parent
        self.initial_directory = initial_directory
        self.log_callback = log_callback
        self.progress_callback = progress_callback
        self.parent_window = parent_window
        
        # 変数
        self.directory_var = tk.StringVar(value=initial_directory)
        self.recursive_var = tk.BooleanVar(value=True)
        self.include_patterns_var = tk.StringVar(value="*")
        self.exclude_patterns_var = tk.StringVar(value="")
        
        # 変更操作関連
        self.operation_var = tk.StringVar(value="add_prefix")
        self.prefix_var = tk.StringVar()
        self.suffix_var = tk.StringVar()
        self.find_text_var = tk.StringVar()
        self.replace_text_var = tk.StringVar()
        self.remove_prefix_var = tk.StringVar()
        self.remove_suffix_var = tk.StringVar()
        
        # ファイルリスト
        self.file_list = []
        
        # スレッド制御
        self.is_running = False
        
        self.create_widgets()
        
    def log_info(self, message):
        """ログメッセージを出力"""
        if self.log_callback:
            self.log_callback(f"[補助機能] {message}")
        else:
            print(f"INFO: {message}")
    
    def log_error(self, message):
        """エラーメッセージを出力"""
        if self.log_callback:
            self.log_callback(f"[補助機能] エラー: {message}")
        else:
            print(f"ERROR: {message}")
    
    def update_progress(self, value, max_value=100):
        """進捗を更新"""
        if self.progress_callback:
            percentage = int((value / max_value) * 100) if max_value > 0 else 0
            self.progress_callback(percentage)
        
    def create_widgets(self):
        """ウィジェットを作成"""
        self.frame = ttk.Frame(self.parent)
        
        # ディレクトリ選択エリア
        self.create_directory_area()
        
        # ファイルフィルタエリア
        self.create_filter_area()
        
        # 変更操作エリア
        self.create_operation_area()
        
        # 実行ボタンエリア
        self.create_execution_area()
        
    def create_directory_area(self):
        """ディレクトリ選択エリアを作成"""
        dir_frame = ttk.LabelFrame(self.frame, text="対象ディレクトリ", padding="10")
        dir_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # ディレクトリパス
        ttk.Label(dir_frame, text="ディレクトリ:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        ttk.Entry(dir_frame, textvariable=self.directory_var, width=60).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(dir_frame, text="参照", command=self.browse_directory).grid(row=0, column=2, padx=5)
        
        # 再帰検索オプション
        ttk.Checkbutton(dir_frame, text="サブディレクトリも含める", variable=self.recursive_var).grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=(5, 0))
        
        dir_frame.columnconfigure(1, weight=1)
        
    def create_filter_area(self):
        """ファイルフィルタエリアを作成"""
        filter_frame = ttk.LabelFrame(self.frame, text="ファイルフィルタ", padding="10")
        filter_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 含めるパターン
        ttk.Label(filter_frame, text="含めるパターン:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        ttk.Entry(filter_frame, textvariable=self.include_patterns_var, width=40).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Label(filter_frame, text="(例: *.txt,*.sql)").grid(row=0, column=2, sticky=tk.W, padx=5)
        
        # 除外するパターン
        ttk.Label(filter_frame, text="除外するパターン:").grid(row=1, column=0, sticky=tk.W, padx=(0, 5), pady=(5, 0))
        ttk.Entry(filter_frame, textvariable=self.exclude_patterns_var, width=40).grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=(5, 0))
        ttk.Label(filter_frame, text="(例: *backup*,*temp*)").grid(row=1, column=2, sticky=tk.W, padx=5, pady=(5, 0))
        
        filter_frame.columnconfigure(1, weight=1)
        
    def create_operation_area(self):
        """変更操作エリアを作成"""
        op_frame = ttk.LabelFrame(self.frame, text="ファイル名変更操作", padding="10")
        op_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 操作選択
        ttk.Label(op_frame, text="操作:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        op_combo = ttk.Combobox(op_frame, textvariable=self.operation_var, state="readonly", width=20)
        op_combo['values'] = [
            "add_prefix",    # 前綴を追加
            "add_suffix",    # 后綴を追加  
            "remove_prefix", # 前綴を削除
            "remove_suffix", # 后綴を削除
            "replace_text"   # テキスト置換
        ]
        op_combo.grid(row=0, column=1, sticky=tk.W, padx=5)
        op_combo.bind('<<ComboboxSelected>>', self.on_operation_changed)
        
        # 操作パラメータフレーム
        self.param_frame = ttk.Frame(op_frame)
        self.param_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # 初期操作タイプに応じてパラメータを表示
        self.update_parameter_widgets()
        
        op_frame.columnconfigure(2, weight=1)
        
    def create_execution_area(self):
        """実行ボタンエリアを作成"""
        exec_frame = ttk.Frame(self.frame)
        exec_frame.pack(fill=tk.X, padx=5, pady=20)
        
        # 実行ボタンを中央に配置
        button_frame = ttk.Frame(exec_frame)
        button_frame.pack(expand=True)
        
        self.execute_button = ttk.Button(button_frame, text="ファイル名変更を実行", 
                                       command=self.execute_rename, width=25)
        self.execute_button.pack(pady=10)
        
        # 説明ラベル
        info_label = ttk.Label(exec_frame, 
                              text="※ 処理結果はCSVファイルに出力され、自動的に開かれます。",
                              font=("Arial", 9), foreground="gray")
        info_label.pack(pady=(0, 10))
        
    def browse_directory(self):
        """ディレクトリを参照"""
        directory = filedialog.askdirectory(initialdir=self.directory_var.get())
        if directory:
            self.directory_var.set(directory)
            self.log_info(f"ディレクトリを選択: {directory}")
            
    def on_operation_changed(self, event=None):
        """操作タイプが変更された時の処理"""
        self.update_parameter_widgets()
        
    def update_parameter_widgets(self):
        """パラメータウィジェットを更新"""
        # 既存のウィジェットをクリア
        for widget in self.param_frame.winfo_children():
            widget.destroy()
            
        operation = self.operation_var.get()
        
        if operation == "add_prefix":
            ttk.Label(self.param_frame, text="追加する前綴:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
            ttk.Entry(self.param_frame, textvariable=self.prefix_var, width=30).grid(row=0, column=1, sticky=tk.W, padx=5)
            
        elif operation == "add_suffix":
            ttk.Label(self.param_frame, text="追加する后綴:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
            ttk.Entry(self.param_frame, textvariable=self.suffix_var, width=30).grid(row=0, column=1, sticky=tk.W, padx=5)
            
        elif operation == "remove_prefix":
            ttk.Label(self.param_frame, text="削除する前綴:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
            ttk.Entry(self.param_frame, textvariable=self.remove_prefix_var, width=30).grid(row=0, column=1, sticky=tk.W, padx=5)
            
        elif operation == "remove_suffix":
            ttk.Label(self.param_frame, text="削除する后綴:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
            ttk.Entry(self.param_frame, textvariable=self.remove_suffix_var, width=30).grid(row=0, column=1, sticky=tk.W, padx=5)
            
        elif operation == "replace_text":
            ttk.Label(self.param_frame, text="検索テキスト:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
            ttk.Entry(self.param_frame, textvariable=self.find_text_var, width=25).grid(row=0, column=1, sticky=tk.W, padx=5)
            ttk.Label(self.param_frame, text="置換テキスト:").grid(row=0, column=2, sticky=tk.W, padx=(10, 5))
            ttk.Entry(self.param_frame, textvariable=self.replace_text_var, width=25).grid(row=0, column=3, sticky=tk.W, padx=5)
            
    def scan_files(self, directory: str) -> List[str]:
        """ファイルをスキャン"""
        files = []
        include_patterns = [p.strip() for p in self.include_patterns_var.get().split(',') if p.strip()]
        exclude_patterns = [p.strip() for p in self.exclude_patterns_var.get().split(',') if p.strip()]
        
        if not include_patterns:
            include_patterns = ['*']
            
        if self.recursive_var.get():
            for root, dirs, filenames in os.walk(directory):
                for filename in filenames:
                    if self.should_include_file(filename, include_patterns, exclude_patterns):
                        files.append(os.path.join(root, filename))
        else:
            for filename in os.listdir(directory):
                filepath = os.path.join(directory, filename)
                if os.path.isfile(filepath) and self.should_include_file(filename, include_patterns, exclude_patterns):
                    files.append(filepath)
                    
        return files
        
    def should_include_file(self, filename: str, include_patterns: List[str], exclude_patterns: List[str]) -> bool:
        """ファイルを含めるかどうかを判定"""
        # 含めるパターンをチェック
        included = any(fnmatch.fnmatch(filename, pattern) for pattern in include_patterns)
        if not included:
            return False
            
        # 除外パターンをチェック
        excluded = any(fnmatch.fnmatch(filename, pattern) for pattern in exclude_patterns)
        return not excluded
        
    def generate_new_filename(self, filename: str, operation: str) -> str:
        """新しいファイル名を生成"""
        name, ext = os.path.splitext(filename)
        
        if operation == "add_prefix":
            prefix = self.prefix_var.get()
            return f"{prefix}{filename}"
            
        elif operation == "add_suffix":
            suffix = self.suffix_var.get()
            return f"{name}{suffix}{ext}"
            
        elif operation == "remove_prefix":
            prefix = self.remove_prefix_var.get()
            if filename.startswith(prefix):
                return filename[len(prefix):]
            return filename
            
        elif operation == "remove_suffix":
            suffix = self.remove_suffix_var.get()
            if name.endswith(suffix):
                return f"{name[:-len(suffix)]}{ext}"
            return filename
            
        elif operation == "replace_text":
            find_text = self.find_text_var.get()
            replace_text = self.replace_text_var.get()
            if find_text:
                return filename.replace(find_text, replace_text)
            return filename
            
        return filename
        
    def execute_rename(self):
        """ファイル名変更を実行"""
        directory = self.directory_var.get().strip()
        if not directory or not os.path.exists(directory):
            messagebox.showerror("エラー", "有効なディレクトリを選択してください。")
            return
            
        operation = self.operation_var.get()
        
        # パラメータ検証
        if operation in ["add_prefix", "remove_prefix"] and not self.prefix_var.get() and not self.remove_prefix_var.get():
            messagebox.showerror("エラー", "前綴を入力してください。")
            return
        elif operation in ["add_suffix", "remove_suffix"] and not self.suffix_var.get() and not self.remove_suffix_var.get():
            messagebox.showerror("エラー", "后綴を入力してください。")
            return
        elif operation == "replace_text" and not self.find_text_var.get():
            messagebox.showerror("エラー", "検索テキストを入力してください。")
            return
            
        # 確認ダイアログ
        if not messagebox.askyesno("確認", "ファイル名の変更を実行しますか？\n\n注意: この操作は元に戻せません。"):
            return
            
        # バックグラウンドで実行
        def execute_in_thread():
            try:
                self.is_running = True
                self.execute_button.config(state='disabled', text='実行中...')
                
                self.log_info("ファイル名変更処理を開始します...")
                
                # ファイルリストを取得
                self.file_list = self.scan_files(directory)
                total_files = len(self.file_list)
                
                if total_files == 0:
                    self.log_info("対象ファイルが見つかりませんでした")
                    messagebox.showinfo("情報", "対象ファイルが見つかりませんでした。")
                    return
                
                self.log_info(f"{total_files}個のファイルを処理します")
                
                success_count = 0
                error_count = 0
                results = []
                
                for i, filepath in enumerate(self.file_list):
                    if not self.is_running:  # キャンセルチェック
                        self.log_info("ファイル名変更処理がキャンセルされました")
                        break
                        
                    try:
                        directory_path = os.path.dirname(filepath)
                        original_name = os.path.basename(filepath)
                        new_name = self.generate_new_filename(original_name, operation)
                        
                        result = {
                            "original_name": original_name,
                            "new_name": new_name,
                            "status": "変更なし",
                            "error": ""
                        }
                        
                        if new_name != original_name:
                            new_filepath = os.path.join(directory_path, new_name)
                            
                            # 同名ファイルが存在するかチェック
                            if os.path.exists(new_filepath):
                                error_count += 1
                                result["status"] = "エラー"
                                result["error"] = "ファイルが既に存在"
                                self.log_error(f"スキップ: {original_name} (同名ファイルが存在)")
                            else:
                                # ファイル名を変更
                                os.rename(filepath, new_filepath)
                                success_count += 1
                                result["status"] = "成功"
                                self.log_info(f"変更完了: {original_name} → {new_name}")
                        
                        results.append(result)
                        
                        # 進捗更新
                        self.update_progress(i + 1, total_files)
                        
                    except Exception as e:
                        error_count += 1
                        error_msg = f"{os.path.basename(filepath)}: {e}"
                        results.append({
                            "original_name": os.path.basename(filepath),
                            "new_name": "",
                            "status": "エラー", 
                            "error": str(e)
                        })
                        self.log_error(f"ファイル変更エラー: {error_msg}")
                
                if self.is_running:  # キャンセルされていない場合のみ結果を保存
                    # 結果をCSVに出力
                    csv_path = self.save_results_to_csv(results, operation)
                    
                    # 結果表示
                    message = f"変更完了\n成功: {success_count}件\nエラー: {error_count}件\n変更なし: {total_files - success_count - error_count}件"
                    self.log_info(message.replace('\n', ', '))
                    
                    # CSVファイルを開く
                    if csv_path and messagebox.askyesno("完了", f"{message}\n\nCSVファイルを開きますか？"):
                        self.open_csv_file(csv_path)
                    elif not csv_path:
                        messagebox.showinfo("完了", message)
                
            except Exception as e:
                error_msg = f"ファイル名変更エラー: {e}"
                self.log_error(error_msg)
                messagebox.showerror("エラー", error_msg)
            finally:
                self.is_running = False
                self.execute_button.config(state='normal', text='ファイル名変更を実行')
                self.update_progress(0, 100)  # 進捗をリセット
        
        # スレッドで実行
        thread = threading.Thread(target=execute_in_thread, daemon=True)
        thread.start()
    
    def save_results_to_csv(self, results: List[Dict], operation: str) -> str:
        """結果をCSVファイルに保存"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csv_filename = f"ファイル名変更結果_{timestamp}.csv"
            csv_path = get_csv_output_path(csv_filename)
            
            with open(csv_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.writer(csvfile)
                
                # ヘッダー行
                writer.writerow([
                    "実行日時", 
                    "操作タイプ", 
                    "元のファイル名", 
                    "新しいファイル名",
                    "ステータス",
                    "エラー詳細"
                ])
                
                # データ行
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                for result in results:
                    writer.writerow([
                        current_time,
                        operation,
                        result["original_name"],
                        result["new_name"],
                        result["status"],
                        result.get("error", "")
                    ])
            
            self.log_info(f"結果をCSVファイルに保存しました: {csv_path}")
            return csv_path
            
        except Exception as e:
            self.log_error(f"CSV保存エラー: {e}")
            return None
    
    def open_csv_file(self, csv_path: str):
        """CSVファイルを開く"""
        try:
            if platform.system() == "Windows":
                os.startfile(csv_path)
            elif platform.system() == "Darwin":
                subprocess.run(["open", csv_path])
            else:
                subprocess.run(["xdg-open", csv_path])
            
            self.log_info(f"CSVファイルを開きました: {csv_path}")
        except Exception as e:
            self.log_error(f"CSVファイルを開けませんでした: {e}")
            messagebox.showerror("エラー", f"CSVファイルを開けませんでした: {e}")