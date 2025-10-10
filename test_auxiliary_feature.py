#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
補助機能テストスクリプト
ファイル名編集機能をテスト
"""

import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys

# プロジェクトルートをパスに追加
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from gui.auxiliary_window import AuxiliaryWindow


def test_auxiliary_window():
    """補助機能ウィンドウをテスト"""
    # メインウィンドウを作成
    root = tk.Tk()
    root.title("補助機能テスト")
    root.geometry("400x300")
    
    # 中央に配置
    root.update_idletasks()
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - 400) // 2
    y = (screen_height - 300) // 2
    root.geometry(f"400x300+{x}+{y}")
    
    # メインフレーム
    main_frame = ttk.Frame(root, padding="20")
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # タイトル
    title_label = ttk.Label(main_frame, text="補助機能テスト", font=("Arial", 16, "bold"))
    title_label.pack(pady=(0, 20))
    
    # 説明
    desc_label = ttk.Label(main_frame, 
                          text="このテストは新しいファイル名編集機能を確認します。\n"
                               "下のボタンをクリックして補助機能ウィンドウを開いてください。",
                          justify=tk.CENTER)
    desc_label.pack(pady=(0, 20))
    
    # 初期ディレクトリ設定
    initial_dir = project_root
    
    def open_auxiliary():
        """補助機能ウィンドウを開く"""
        try:
            aux_window = AuxiliaryWindow(root, initial_dir)
            aux_window.show()
        except Exception as e:
            messagebox.showerror("エラー", f"補助機能ウィンドウを開けませんでした:\n{e}")
    
    # ボタン
    open_button = ttk.Button(main_frame, text="補助機能を開く", 
                            command=open_auxiliary, width=20)
    open_button.pack(pady=10)
    
    # 終了ボタン
    quit_button = ttk.Button(main_frame, text="終了", 
                            command=root.quit, width=20)
    quit_button.pack(pady=5)
    
    # 情報表示
    info_label = ttk.Label(main_frame, 
                          text=f"初期ディレクトリ: {initial_dir}",
                          font=("Arial", 8))
    info_label.pack(side=tk.BOTTOM, pady=(20, 0))
    
    print("補助機能テストを開始します...")
    print(f"初期ディレクトリ: {initial_dir}")
    
    # メインループ開始
    root.mainloop()


if __name__ == "__main__":
    test_auxiliary_window()