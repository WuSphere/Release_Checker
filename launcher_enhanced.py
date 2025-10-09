#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Release Checker 启动器 - 增强版
支持选择运行原版或模块化版本
"""

import sys
import os
import subprocess

def check_dependencies():
    """检查依赖"""
    print("依存関係をチェック中...")
    
    try:
        import tkinter as tk
        print("✓ tkinter 使用可能")
    except ImportError:
        print("✗ tkinter が見つかりません")
        return False
    
    return True

def run_original_version():
    """运行原版"""
    script_path = os.path.join(os.path.dirname(__file__), "release_check_gui.py")
    if os.path.exists(script_path):
        print("元のバージョンを起動中...")
        subprocess.run([sys.executable, script_path])
    else:
        print("✗ release_check_gui.py が見つかりません")

def run_modular_version():
    """运行模块化版本"""
    script_path = os.path.join(os.path.dirname(__file__), "main.py")
    if os.path.exists(script_path):
        print("モジュール版を起動中...")
        subprocess.run([sys.executable, script_path])
    else:
        print("✗ main.py が見つかりません")

def main():
    """主函数"""
    print("=== Release Checker 起動器 ===")
    print()
    
    if not check_dependencies():
        print("依存関係の問題があります。")
        input("Enterキーを押して終了...")
        return
    
    print("バージョンを選択してください:")
    print("1. 元のバージョン (release_check_gui.py)")
    print("2. モジュール版 (main.py) [推奨]")
    print("3. 終了")
    print()
    
    while True:
        choice = input("選択 (1-3): ").strip()
        
        if choice == "1":
            run_original_version()
            break
        elif choice == "2":
            run_modular_version()
            break
        elif choice == "3":
            print("終了します。")
            break
        else:
            print("無効な選択です。1、2、または3を入力してください。")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n起動がキャンセルされました。")
    except Exception as e:
        print(f"\nエラーが発生しました: {e}")
        input("Enterキーを押して終了...")