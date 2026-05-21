"""
補助機能ウィンドウモジュール
メインウィンドウに重なって表示され、モーダル動作
"""

import tkinter as tk
from tkinter import ttk
from .auxiliary_tabs.filename_editor import FilenameEditorTab


class AuxiliaryWindow:
    """補助機能ウィンドウクラス"""
    
    def __init__(self, parent, initial_directory: str = "", log_callback=None, progress_callback=None):
        self.parent = parent
        self.initial_directory = initial_directory
        self.log_callback = log_callback
        self.progress_callback = progress_callback
        self.window = None
        
    def show(self):
        """補助機能ウィンドウを表示"""
        if self.window is None or not self.window.winfo_exists():
            self.create_window()
        else:
            self.window.lift()
            self.window.focus_force()
            
    def create_window(self):
        """ウィンドウを作成"""
        self.window = tk.Toplevel(self.parent)
        self.window.title("補助機能")
        
        # モーダルウィンドウとして設定
        self.window.transient(self.parent)
        self.window.grab_set()
        
        # ウィンドウサイズと位置を設定（主窗口を覆う形）
        self.position_over_parent()
        
        # リサイズ可能に設定
        self.window.resizable(True, True)
        
        # ウィンドウを前面に表示
        self.window.attributes('-topmost', True)
        
        # ログ出力
        if self.log_callback:
            self.log_callback("補助機能ウィンドウを開きました")
        
        # インターフェース部品を作成
        self.create_widgets()
        
        # ウィンドウ閉じるイベントを設定
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # ウィンドウを中央に表示
        self.window.focus_set()
        
    def position_over_parent(self):
        """親ウィンドウの上に重なるように配置"""
        # 親ウィンドウの位置とサイズを取得
        self.parent.update_idletasks()
        
        parent_x = self.parent.winfo_x()
        parent_y = self.parent.winfo_y()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        
        # 補助ウィンドウのサイズ（親ウィンドウより少し小さく）
        aux_width = min(800, parent_width - 50)
        aux_height = min(600, parent_height - 100)
        
        # 親ウィンドウの中央に配置
        x = parent_x + (parent_width - aux_width) // 2
        y = parent_y + (parent_height - aux_height) // 2
        
        self.window.geometry(f"{aux_width}x{aux_height}+{x}+{y}")
        
    def create_widgets(self):
        """インターフェース部品を作成"""
        # メインフレーム
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # タイトル
        title_label = ttk.Label(main_frame, text="補助機能", font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 10))
        
        # ノートブックコントロール（タブページコンテナ）を作成
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # ファイル名編集タブページを追加
        self.create_filename_editor_tab()
        
        # 閉じるボタン
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="閉じる", command=self.on_close, width=15).pack(side=tk.RIGHT)
        
    def create_filename_editor_tab(self):
        """ファイル名編集タブページを作成"""
        # ファイル名編集タブを作成
        self.filename_editor = FilenameEditorTab(
            self.notebook, 
            self.initial_directory,
            log_callback=self.log_callback,
            progress_callback=self.progress_callback,
            parent_window=self.window
        )
        self.notebook.add(self.filename_editor.frame, text="ファイル名編集")
        
    def on_close(self):
        """ウィンドウを閉じる時の処理"""
        if self.log_callback:
            self.log_callback("補助機能ウィンドウを閉じました")
        
        # モーダルを解除
        self.window.grab_release()
        self.window.destroy()
        self.window = None