#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
モジュール化版テストスクリプト
各モジュールが正しくインポートして動作するかテスト
"""

import sys
import os

# プロジェクトルートディレクトリをPythonパスに追加
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def test_imports():
    """モジュールインポートをテスト"""
    print("=== モジュールインポートテスト ===")
    
    try:
        from core.config_manager import ConfigManager
        print("✓ ConfigManager インポート成功")
    except Exception as e:
        print(f"✗ ConfigManager インポート失敗: {e}")
        return False
    
    try:
        from core.scanner import FileScanner
        print("✓ FileScanner インポート成功")
    except Exception as e:
        print(f"✗ FileScanner インポート失敗: {e}")
        return False
    
    try:
        from gui.components.progress_bar import ProgressDisplay
        print("✓ ProgressDisplay インポート成功")
    except Exception as e:
        print(f"✗ ProgressDisplay インポート失敗: {e}")
        return False
    
    try:
        from gui.components.log_display import LogDisplay
        print("✓ LogDisplay インポート成功")
    except Exception as e:
        print(f"✗ LogDisplay インポート失敗: {e}")
        return False
    
    try:
        from gui.components.file_browser import FileBrowser
        print("✓ FileBrowser インポート成功")
    except Exception as e:
        print(f"✗ FileBrowser インポート失敗: {e}")
        return False
    
    return True

def test_config_manager():
    """設定マネージャーをテスト"""
    print("\n=== ConfigManager 機能テスト ===")
    
    try:
        from core.config_manager import ConfigManager
        
        # 创建設定マネージャー
        config_manager = ConfigManager()
        print("✓ ConfigManager インスタンス作成成功")
        
        # テスト默认設定
        default_config = config_manager.get_default_config()
        print(f"✓ 默认設定获取成功: {len(default_config)} 个設定项")
        
        # テスト設定验证
        is_valid = config_manager.validate_config(default_config)
        print(f"✓ 設定验证: {'通過' if is_valid else '失敗'}")
        
        return True
        
    except Exception as e:
        print(f"✗ ConfigManager テスト失敗: {e}")
        return False

def test_file_scanner():
    """テスト文件扫描器"""
    print("\n=== FileScanner 功能テスト ===")
    
    try:
        from core.scanner import FileScanner
        
        # 创建扫描器
        scanner = FileScanner()
        print("✓ FileScanner インスタンス作成成功")
        
        # テストディレクトリ検証
        current_dir = os.path.dirname(__file__)
        is_valid, message = scanner.validate_directory(current_dir)
        print(f"✓ ディレクトリ検証: {'通過' if is_valid else '失敗'} - {message}")
        
        # テストファイルリスト取得
        file_list = scanner.get_file_list(current_dir, ["*.py"], False)
        print(f"✓ ファイルリスト取得成功: 発見した {len(file_list)} 個のPythonファイル")
        
        return True
        
    except Exception as e:
        print(f"✗ FileScanner テスト失敗: {e}")
        return False

def test_tkinter():
    """テストtkinter是否可用"""
    print("\n=== Tkinter 可用性テスト ===")
    
    try:
        import tkinter as tk
        print("✓ tkinter インポート成功")
        
        # 尝试创建根窗口（但不显示）
        root = tk.Tk()
        root.withdraw()  # 隐藏窗口
        print("✓ tkinter ルートウィンドウ作成成功")
        
        root.destroy()
        return True
        
    except Exception as e:
        print(f"✗ tkinter テスト失敗: {e}")
        return False

def main():
    """主テスト函数"""
    print("模块化版本 Release Checker テスト")
    print("=" * 50)
    
    all_passed = True
    
    # 运行各项テスト
    tests = [
        test_imports,
        test_config_manager,
        test_file_scanner,
        test_tkinter
    ]
    
    for test in tests:
        if not test():
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 所有テスト通過！モジュール化版が正常に動作可能。")
        print("\nGUIアプリケーションを起動:")
        print("python main.py")
    else:
        print("❌ 某些テスト失敗，请检查错误并修复。")
    
    return all_passed

if __name__ == "__main__":
    main()