#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
リリースチェッカー GUI 起動チェッカー
必要なライブラリが利用可能かチェックしてからGUIを起動する
"""

import sys
import subprocess

def check_and_install_dependencies():
    """必要な依存関係をチェック"""
    try:
        import tkinter
        print("✓ tkinter は利用可能です")
    except ImportError:
        print("✗ tkinter が見つかりません")
        print("  Windows: Python標準のtkinterが利用できない場合があります")
        print("  解決方法: Pythonを再インストールするか、tkinterを含むPythonディストリビューションを使用してください")
        return False
    
    # 元のスキャンモジュールが存在するかチェック
    try:
        from release_check import scan_with_config, write_csv
        print("✓ release_check.py が見つかりました")
    except ImportError as e:
        print(f"✗ release_check.py が見つかりません: {e}")
        print("  release_check.py が同じフォルダにあることを確認してください")
        return False
    
    return True

def main():
    print("リリースチェッカー GUI 起動チェック")
    print("=" * 50)
    
    if not check_and_install_dependencies():
        print("\n依存関係のチェックに失敗しました。")
        input("何かキーを押して終了...")
        sys.exit(1)
    
    print("\n依存関係のチェックが完了しました。GUIを起動します...")
    
    try:
        from release_check_gui import main as gui_main
        gui_main()
    except Exception as e:
        print(f"\nGUIの起動に失敗しました: {e}")
        input("何かキーを押して終了...")
        sys.exit(1)

if __name__ == "__main__":
    main()