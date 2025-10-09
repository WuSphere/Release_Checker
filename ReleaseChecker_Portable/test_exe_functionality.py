#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
exe版機能検証スクリプト
パッケージ化されたexeがCSVを同階層ディレクトリに正しく出力できるかテスト
"""

import os
import sys
import subprocess
import time
from datetime import datetime


def test_exe_csv_output():
    """exe版のCSV出力機能をテスト"""
    print("exe版CSV出力機能テスト")
    print("=" * 50)
    
    # exeファイルの存在確認
    exe_path = "ReleaseChecker.exe"
    if not os.path.exists(exe_path):
        print(f"❌ exeファイルが見つかりません: {exe_path}")
        return False
    
    print(f"✓ exeファイルを発見: {exe_path}")
    print(f"  ファイルサイズ: {os.path.getsize(exe_path):,} bytes")
    
    # 設定ファイルの確認
    config_path = "config.json"
    if os.path.exists(config_path):
        print(f"✓ 設定ファイルが存在: {config_path}")
    else:
        print(f"⚠️  設定ファイルが存在しません、デフォルト設定を使用")
    
    # 現在のディレクトリ内のCSVファイル一覧を取得（実行前）
    current_dir = os.getcwd()
    csv_files_before = [f for f in os.listdir(current_dir) if f.endswith('.csv')]
    print(f"📊 実行前CSVファイル数: {len(csv_files_before)}")
    
    print("\n注意: パッケージ化されたexeは以下を行うはずです:")
    print("1. exe同階層ディレクトリのconfig.jsonを自動使用")
    print("2. 生成されたCSVファイルをexe同階層ディレクトリに保存")
    print("3. 日本語ファイル名とパスの正常処理")
    
    return True


def create_test_structure():
    """テストファイル構造を作成"""
    print("\nテストファイル構造の作成")
    print("=" * 30)
    
    test_dir = "test_files"
    if not os.path.exists(test_dir):
        os.makedirs(test_dir)
        print(f"✓ テストディレクトリを作成: {test_dir}")
    
    # テストファイルを作成
    test_files = [
        ("test1.txt", "Hello World\nテスト内容"),
        ("test2.sql", "SELECT * FROM users WHERE name = 'テスト';"),
        ("テスト.txt", "日本語のテストファイル\nキーワード: リリース"),
    ]
    
    for filename, content in test_files:
        file_path = os.path.join(test_dir, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✓ 作成: {file_path}")
    
    return os.path.abspath(test_dir)


def update_config_for_test(test_dir):
    """テスト用設定ファイルを更新"""
    print(f"\n設定ファイルの更新")
    print("=" * 30)
    
    import json
    
    # 既存設定を読み込み
    config_path = "config.json"
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except:
        config = {}
    
    # 設定を更新
    config.update({
        "root_dir": test_dir,
        "file_globs": ["*.txt", "*.sql"],
        "recursive": True,
        "keywords": ["テスト", "リリース"],
        "csv_encoding": "utf-8-sig"
    })
    
    # 設定を保存
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4, ensure_ascii=False)
    
    print(f"✓ 設定を更新しました: {config_path}")
    print(f"  スキャンディレクトリ: {test_dir}")
    print(f"  ファイルパターン: {config['file_globs']}")
    print(f"  キーワード: {config['keywords']}")


def main():
    """メイン関数"""
    print("ReleaseChecker exe版テスト")
    print("=" * 60)
    
    # exe基本情報をチェック
    if not test_exe_csv_output():
        return
    
    # テストファイル構造を作成
    test_dir = create_test_structure()
    
    # 設定ファイルを更新
    update_config_for_test(test_dir)
    
    print("\n" + "=" * 60)
    print("🎯 テスト準備完了！")
    print("\n手動テスト手順:")
    print("1. ReleaseChecker.exe をダブルクリックしてプログラムを起動")
    print("2. プログラム内で 'スキャン実行' をクリックしてスキャンを開始")
    print("3. 現在のディレクトリにCSVファイルが生成されるかチェック")
    print("4. CSVファイルの内容にテストファイル情報が含まれているか検証")
    
    print(f"\n期待される結果:")
    print(f"- {test_dir} ディレクトリ下の3つのテストファイルがスキャンされるはず")
    print(f"- 現在のディレクトリに スキャン結果_*.csv ファイルが生成されるはず")
    print(f"- CSVファイルにはテスト.txtやtest1.txt等のファイル情報が含まれるはず")
    
    print(f"\nテストファイル場所: {test_dir}")
    print(f"設定ファイル場所: {os.path.abspath('config.json')}")


if __name__ == "__main__":
    main()