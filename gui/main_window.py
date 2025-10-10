"""
メインウィンドウモジュール - 完全機能版
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import os
import json
import csv
from datetime import datetime

from core.config_manager import ConfigManager
from core.scanner import FileScanner
from core.encoding_detector import EncodingDetector
from core.keyword_checker import KeywordChecker
from core.encoding_converter import EncodingConverter
from utils.app_paths import get_csv_output_path
from gui.components.progress_bar import ProgressDisplay
from gui.components.log_display import LogDisplay
from gui.tabs.basic_settings import BasicSettingsTab
from gui.tabs.keyword_settings import KeywordSettingsTab
from gui.tabs.encoding_settings import EncodingSettingsTab
from .auxiliary_window import AuxiliaryWindow


class MainWindow:
    """メインウィンドウクラス - 完全機能版"""
    
    def __init__(self, root, config_manager: ConfigManager):
        self.root = root
        self.config_manager = config_manager
        
        # コアコンポーネント
        self.scanner = FileScanner()
        self.encoding_detector = EncodingDetector()
        self.keyword_checker = KeywordChecker()
        self.encoding_converter = EncodingConverter()
        
        self.setup_window()
        self.create_widgets()
        self.load_config()
    
    def setup_window(self):
        """ウィンドウプロパティを設定"""
        self.root.title("リリースチェッカー - モジュール版")
        self.root.geometry("900x800")
    
    def create_widgets(self):
        """インターフェースコンポーネントを作成"""
        # メインフレーム
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建标签页
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # 创建各个标签页
        self.basic_tab = BasicSettingsTab(self.notebook)
        self.keyword_tab = KeywordSettingsTab(self.notebook)
        self.encoding_tab = EncodingSettingsTab(self.notebook)
        
        # 执行按钮区域
        self.create_execution_area(main_frame)
        
        # 进度显示
        self.progress_display = ProgressDisplay(main_frame)
        
        # 日志显示
        self.log_display = LogDisplay(main_frame)
    
    def create_execution_area(self, parent):
        """実行ボタンエリアを作成"""
        exec_frame = ttk.Frame(parent)
        exec_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(exec_frame, text="スキャン実行", command=self.run_scan, width=20).pack(side=tk.LEFT, padx=5)
        ttk.Button(exec_frame, text="エンコード変換", command=self.run_encoding_fix, width=20).pack(side=tk.LEFT, padx=5)
        ttk.Button(exec_frame, text="設定を保存", command=self.save_config, width=20).pack(side=tk.LEFT, padx=5)
        ttk.Button(exec_frame, text="補助機能", command=self.open_auxiliary_functions, width=20).pack(side=tk.LEFT, padx=5)
    
    def load_config(self):
        """加载配置"""
        try:
            config = self.config_manager.load_config()
            
            # 加载基本设置
            self.basic_tab.set_config(config)
            
            # 加载关键词
            keywords = config.get("keywords", [])
            self.keyword_tab.set_keywords(keywords)
            
            # 加载编码规则
            folder_encoding_rules = config.get("folder_encoding_rules", {})
            self.encoding_tab.set_encoding_rules(folder_encoding_rules)
            
            self.log_display.log_info("設定ファイルを読み込みました")
            
        except Exception as e:
            self.log_display.log_error(f"設定読み込みエラー: {e}")
    
    def save_config(self, show_popup=True):
        """設定を保存"""
        try:
            # すべての設定を収集
            config = self.basic_tab.get_config()
            config["keywords"] = self.keyword_tab.get_keywords()
            config["folder_encoding_rules"] = self.encoding_tab.get_encoding_rules()
            
            self.config_manager.save_config(config)
            
            if show_popup:
                messagebox.showinfo("保存完了", "設定ファイルを保存しました。", parent=self.root)
            self.log_display.log_info("設定ファイルを保存しました")
            
        except Exception as e:
            self.log_display.log_error(f"設定保存エラー: {e}")
            messagebox.showerror("エラー", f"設定ファイルの保存に失敗しました: {e}", parent=self.root)
    
    def run_scan(self):
        """完全スキャンを実行"""
        try:
            # 基本設定を取得
            basic_config = self.basic_tab.get_config()
            
            # 設定を検証
            if not basic_config["root_dir"]:
                messagebox.showerror("エラー", "対象ディレクトリを選択してください。", parent=self.root)
                return
            
            if not os.path.exists(basic_config["root_dir"]):
                messagebox.showerror("エラー", "対象ディレクトリが存在しません。", parent=self.root)
                return
            
            # スキャンを開始（設定の自動保存なし）
            self.log_display.log_info("スキャンを開始します...")
            self.progress_display.reset_progress()
            
            # 新しいスレッドでスキャンを実行
            def scan_thread():
                try:
                    self.root.after(0, lambda: self.progress_display.update_progress(10, "設定準備中..."))
                    
                    # 設定を準備
                    config = {
                        **basic_config,
                        "keywords": self.keyword_tab.get_keywords(),
                        "folder_encoding_rules": self.encoding_tab.get_encoding_rules()
                    }
                    
                    self.root.after(0, lambda: self.progress_display.update_progress(20, "ファイルスキャン中..."))
                    
                    # スキャンを実行
                    def progress_callback(current, total, message=""):
                        if total > 0:
                            progress = 20 + int((current / total) * 60)  # 20-80%
                            self.root.after(0, lambda: self.progress_display.update_progress(progress, f"処理中... {current}/{total}"))
                    
                    rows = self.scan_with_config(config, progress_callback)
                    
                    self.root.after(0, lambda: self.progress_display.update_progress(90, "CSV出力中..."))
                    
                    # CSVを出力
                    csv_filename = f"スキャン結果_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                    csv_path = get_csv_output_path(csv_filename)
                    
                    self.write_csv(rows, csv_path, config["csv_encoding"])
                    
                    self.root.after(0, lambda: self.progress_display.update_progress(100, "完了"))
                    self.root.after(0, lambda: self.log_display.log_info(f"スキャン完了: {csv_path}"))
                    self.root.after(0, lambda: self.show_completion_dialog("スキャン", csv_path))
                    
                except Exception as e:
                    self.root.after(0, lambda: self.progress_display.reset_progress())
                    self.root.after(0, lambda: self.log_display.log_error(f"スキャンエラー: {e}"))
                    self.root.after(0, lambda: messagebox.showerror("エラー", f"スキャン中にエラーが発生しました: {e}", parent=self.root))
            
            threading.Thread(target=scan_thread, daemon=True).start()
            
        except Exception as e:
            self.log_display.log_error(f"スキャン実行エラー: {e}")
            messagebox.showerror("エラー", f"スキャン実行中にエラーが発生しました: {e}", parent=self.root)
    
    def scan_with_config(self, cfg, progress_callback=None):
        """設定を使用してスキャンを実行"""
        root = cfg["root_dir"]
        globs = cfg.get("file_globs", ["*"])
        recursive = bool(cfg.get("recursive", True))
        
        keywords = cfg.get("keywords", [])
        keywords = [str(keyword) for keyword in keywords]
        folder_encoding_rules = cfg.get("folder_encoding_rules", {})
        enable_keyword_check = cfg.get("enable_keyword_check", True)
        enable_encoding_check = cfg.get("enable_encoding_check", True)
        
        # 获取文件列表
        file_list = self.scanner.get_file_list(root, globs, recursive)
        total_files = len(file_list)
        
        rows = []
        for i, path in enumerate(file_list):
            try:
                # 进度更新
                if progress_callback:
                    progress_callback(i, total_files, f"処理中... {os.path.basename(path)}")
                
                # 读取文件并检测编码
                text, det = self.encoding_detector.read_text_with_detect(path)
                
                # 关键词检查
                if enable_keyword_check and keywords:
                    keyword_check = self.keyword_checker.check_keywords(text, keywords)
                else:
                    keyword_check = {
                        "found_codes": {}, "missing_codes": [], "all_found": True, 
                        "is_compliant": True, "total_required": 0, "total_found": 0
                    }
                
                # 编码检查
                if enable_encoding_check and folder_encoding_rules:
                    encoding_check = self.encoding_detector.check_encoding_compliance(path, folder_encoding_rules)
                else:
                    encoding_check = {
                        "compliant": True, "expected_encoding": None, "detected_encoding": det.get("encoding"), 
                        "matched_folder": None, "note": "Encoding check disabled or no rules defined"
                    }
                
                rows.append({
                    "path": path,
                    "size_bytes": os.path.getsize(path),
                    "encoding": det.get("encoding"),
                    "confidence": det.get("confidence"),
                    "evidence": json.dumps(det.get("evidence", {}), ensure_ascii=False),
                    "note": det.get("note", ""),
                    "keyword_compliant": keyword_check["is_compliant"],
                    "keyword_all_found": keyword_check["all_found"],
                    "keyword_found_codes": json.dumps(keyword_check["found_codes"], ensure_ascii=False),
                    "keyword_missing_codes": json.dumps(keyword_check["missing_codes"], ensure_ascii=False),
                    "encoding_compliant": encoding_check["compliant"],
                    "expected_encoding": encoding_check["expected_encoding"],
                    "matched_folder": encoding_check["matched_folder"],
                    "encoding_note": encoding_check["note"],
                })
            except Exception as e:
                rows.append({
                    "path": path,
                    "size_bytes": os.path.getsize(path) if os.path.exists(path) else "",
                    "encoding": "",
                    "confidence": "",
                    "evidence": "",
                    "note": f"ERROR: {e}",
                    "keyword_compliant": "",
                    "keyword_all_found": "",
                    "keyword_found_codes": "",
                    "keyword_missing_codes": "",
                    "encoding_compliant": "",
                    "expected_encoding": "",
                    "matched_folder": "",
                    "encoding_note": "",
                })
        return rows
    
    def write_csv(self, rows, csv_path: str, csv_encoding: str = "utf-8-sig"):
        """CSVファイルを書き込み"""
        def get_display_encoding_name(encoding_name):
            if not encoding_name:
                return encoding_name
                
            display_mapping = {
                "utf-8-sig": "UTF-8 BOM",
                "utf-8": "UTF-8",
                "shift_jis": "Shift_JIS",
                "cp932": "CP932",
                "euc-jp": "EUC-JP",
                "iso-2022-jp": "ISO-2022-JP"
            }
            
            return display_mapping.get(encoding_name.lower(), encoding_name)
        
        def get_relative_path(full_path, root_dir):
            try:
                if root_dir and full_path.startswith(root_dir):
                    rel_path = os.path.relpath(full_path, root_dir)
                    return rel_path if rel_path != "." else ""
                return full_path
            except:
                return full_path
        
        # ルートディレクトリを取得
        root_dir = ""
        if rows:
            first_path = rows[0].get("path", "")
            if first_path:
                for r in rows:
                    path = r.get("path", "")
                    if path:
                        common = os.path.commonpath([first_path, path])
                        if not root_dir or len(common) < len(root_dir):
                            root_dir = common
        
        with open(csv_path, "w", newline="", encoding=csv_encoding) as f:
            writer = csv.DictWriter(f, fieldnames=[
                "相対フォルダパス","ファイル名","サイズ(bytes)","検出エンコード","信頼度(%)","検出根拠","期待エンコード",
                "発見キーワード","エンコードチェック","キーワードチェック","最終判定"
            ])
            writer.writeheader()
            for r in rows:
                full_path = r.get("path", "")
                rel_path = get_relative_path(full_path, root_dir) if full_path else ""
                folder_path = os.path.dirname(rel_path) if rel_path else ""
                file_name = os.path.basename(full_path) if full_path else ""
                
                # 信頼度をパーセント表示
                confidence = r.get("confidence", "")
                if confidence and str(confidence).replace(".", "").isdigit():
                    confidence = f"{float(confidence)*100:.1f}"
                
                converted_row = {
                    "相対フォルダパス": folder_path,
                    "ファイル名": file_name,
                    "サイズ(bytes)": r.get("size_bytes", ""),
                    "検出エンコード": get_display_encoding_name(r.get("encoding", "")),
                    "信頼度(%)": confidence,
                    "検出根拠": str(r.get("evidence", "")).replace('"', '""') if r.get("evidence") else "",
                    "期待エンコード": get_display_encoding_name(r.get("expected_encoding", "")),
                    "発見キーワード": str(r.get("keyword_found_codes", "")).replace('"', '""') if r.get("keyword_found_codes") else "",
                    "エンコードチェック": "OK" if r.get("encoding_compliant", True) else "NG",
                    "キーワードチェック": "OK" if r.get("keyword_compliant", True) else "NG",
                    "最終判定": "OK" if (r.get("encoding_compliant", True) and r.get("keyword_compliant", True)) else "NG"
                }
                writer.writerow(converted_row)
    
    def run_encoding_fix(self):
        """运行编码修复"""
        try:
            # 获取基本设置
            basic_config = self.basic_tab.get_config()
            
            # 验证设置
            if not basic_config["root_dir"]:
                messagebox.showerror("エラー", "対象ディレクトリを選択してください。", parent=self.root)
                return
            
            if not os.path.exists(basic_config["root_dir"]):
                messagebox.showerror("エラー", "対象ディレクトリが存在しません。", parent=self.root)
                return
            
            if not basic_config["output_dir"]:
                messagebox.showerror("エラー", "出力ディレクトリを選択してください。", parent=self.root)
                return
            
            # 获取编码规则
            encoding_rules = self.encoding_tab.get_encoding_rules()
            if not encoding_rules:
                messagebox.showerror("エラー", "エンコードルールが設定されていません。\nエンコード設定タブでルールを追加してください。", parent=self.root)
                return
            
            # 开始编码转换
            self.log_display.log_info("エンコード変換を開始します...")
            self.progress_display.reset_progress()
            
            # 在新线程中执行转换
            def conversion_thread():
                try:
                    self.root.after(0, lambda: self.progress_display.update_progress(10, "設定準備中..."))
                    
                    # 准备配置
                    config = {
                        **basic_config,
                        "keywords": self.keyword_tab.get_keywords(),
                        "folder_encoding_rules": encoding_rules
                    }
                    
                    self.root.after(0, lambda: self.progress_display.update_progress(20, "エンコード変換実行中..."))
                    
                    # 执行转换
                    def progress_callback(current, total, message=""):
                        if total > 0:
                            progress = 20 + int((current / total) * 60)  # 20-80%
                            self.root.after(0, lambda: self.progress_display.update_progress(progress, message))
                    
                    results = self.encoding_converter.fix_encoding_issues(config, progress_callback)
                    
                    self.root.after(0, lambda: self.progress_display.update_progress(90, "CSV出力中..."))
                    
                    # 输出CSV
                    csv_filename = f"エンコード変換結果_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                    csv_path = get_csv_output_path(csv_filename)
                    
                    self.encoding_converter.write_fix_csv(results, csv_path, config["csv_encoding"])
                    
                    self.root.after(0, lambda: self.progress_display.update_progress(100, "完了"))
                    self.root.after(0, lambda: self.log_display.log_info(f"エンコード変換完了: {csv_path}"))
                    self.root.after(0, lambda: self.show_completion_dialog("エンコード変換", csv_path))
                    
                except Exception as e:
                    self.root.after(0, lambda: self.progress_display.reset_progress())
                    self.root.after(0, lambda: self.log_display.log_error(f"エンコード変換エラー: {e}"))
                    self.root.after(0, lambda: messagebox.showerror("エラー", f"エンコード変換中にエラーが発生しました: {e}", parent=self.root))
            
            threading.Thread(target=conversion_thread, daemon=True).start()
            
        except Exception as e:
            self.log_display.log_error(f"エンコード変換実行エラー: {e}")
            messagebox.showerror("エラー", f"エンコード変換実行中にエラーが発生しました: {e}", parent=self.root)
    
    def show_completion_dialog(self, operation_name, csv_path):
        """显示完成对话框"""
        import subprocess
        import platform
        
        # 自定义对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("完了")
        dialog.geometry("400x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        dialog.update_idletasks()
        main_x = self.root.winfo_x()
        main_y = self.root.winfo_y()
        main_width = self.root.winfo_width()
        main_height = self.root.winfo_height()
        dialog_width = dialog.winfo_width()
        dialog_height = dialog.winfo_height()
        x = main_x + (main_width // 2) - (dialog_width // 2)
        y = main_y + (main_height // 2) - (dialog_height // 2)
        dialog.geometry(f"+{x}+{y}")
        
        # 内容
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        message_frame = ttk.Frame(main_frame)
        message_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(message_frame, text="✓", font=("Arial", 24), foreground="green").pack(side=tk.LEFT, padx=(0, 10))
        
        message_text = f"{operation_name}が完了しました。\n\n結果: {os.path.basename(csv_path)}"
        ttk.Label(message_frame, text=message_text, font=("Arial", 10)).pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        def open_csv():
            try:
                if platform.system() == "Windows":
                    os.startfile(csv_path)
                elif platform.system() == "Darwin":
                    subprocess.run(["open", csv_path])
                else:
                    subprocess.run(["xdg-open", csv_path])
            except Exception as e:
                messagebox.showerror("エラー", f"ファイルを開けませんでした: {e}")
        
        def open_folder():
            try:
                folder_path = os.path.dirname(csv_path)
                if platform.system() == "Windows":
                    os.startfile(folder_path)
                elif platform.system() == "Darwin":
                    subprocess.run(["open", folder_path])
                else:
                    subprocess.run(["xdg-open", folder_path])
            except Exception as e:
                messagebox.showerror("エラー", f"フォルダを開けませんでした: {e}")
        
        ttk.Button(button_frame, text="CSVを開く", command=open_csv, width=15).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="フォルダを開く", command=open_folder, width=15).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="OK", command=dialog.destroy, width=10).pack(side=tk.RIGHT)
        
        dialog.bind('<Return>', lambda e: dialog.destroy())
        dialog.focus_set()
    
    def open_auxiliary_functions(self):
        """補助機能ウィンドウを開く"""
        
        # 現在の基本設定から初期ディレクトリを取得
        current_config = self.basic_tab.get_config()
        initial_directory = current_config.get("root_dir", "")
        
        # 補助機能ウィンドウを作成
        aux_window = AuxiliaryWindow(
            parent=self.root, 
            initial_directory=initial_directory,
            log_callback=self.log_display.log_info,
            progress_callback=self.progress_display.update_progress
        )
        aux_window.show()