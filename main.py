#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Release Checker - モジュール化版メインエントリポイント
リファクタリング後のメインプログラムエントリ、モジュール化アーキテクチャを採用
"""

import sys
import os

# プロジェクトルートディレクトリをPythonパスに追加
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

try:
    import tkinter as tk
    from gui.main_window import MainWindow
    from core.config_manager import ConfigManager
except ImportError as e:
    print(f"モジュールのインポートに失敗しました: {e}")
    print("必要なモジュールがすべて正しくインストールされていることを確認してください")
    sys.exit(1)


def main():
    """メイン関数"""
    try:
        # メインウィンドウを作成
        root = tk.Tk()
        
        # 設定マネージャーを作成
        config_manager = ConfigManager()
        
        # メインアプリケーションウィンドウを作成
        app = MainWindow(root, config_manager)
        
        # GUIメインループを開始
        root.mainloop()
        
    except Exception as e:
        print(f"アプリケーションの起動に失敗しました: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()