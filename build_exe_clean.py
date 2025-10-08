#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Release Checker 打包脚本
使用 PyInstaller 创建独立的 exe 文件
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def install_pyinstaller():
    """安装 PyInstaller"""
    print("PyInstaller をインストール中...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
        print("✅ PyInstaller インストール完了")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ PyInstaller インストール失敗: {e}")
        return False

def build_exe():
    """构建 exe 文件"""
    print("EXE ファイルをビルド中...")
    
    try:
        # 使用 PyInstaller 构建
        result = subprocess.run([
            sys.executable, "-m", "PyInstaller", 
            "--clean",
            "--onefile",
            "--windowed",
            "--name", "ReleaseChecker",
            "--add-data", "config.json;.",
            "--add-data", "README.md;.",
            "--distpath", "dist",
            "--workpath", "build_temp",
            "--specpath", ".",
            "release_check_gui.py"
        ], check=True, capture_output=True, text=True)
        
        print("✅ EXE ファイルのビルドが完了しました")
        print(f"出力: {result.stdout}")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ ビルド失敗: {e}")
        print(f"エラー出力: {e.stderr}")
        return False

def create_portable_package():
    """创建便携版打包"""
    print("ポータブル版パッケージを作成中...")
    
    package_dir = "ReleaseChecker_Portable"
    
    # 创建打包目录
    if os.path.exists(package_dir):
        shutil.rmtree(package_dir)
    os.makedirs(package_dir)
    
    # 复制必要文件
    files_to_copy = [
        ("dist/ReleaseChecker.exe", "ReleaseChecker.exe"),
        ("config.json", "config.json"),
        ("README.md", "README.md")
    ]
    
    for src_path, dest_name in files_to_copy:
        if os.path.exists(src_path):
            shutil.copy2(src_path, os.path.join(package_dir, dest_name))
            print(f"  📄 {src_path} をコピーしました")
        else:
            print(f"  ⚠️  {src_path} が見つかりません")
    
    # 创建使用说明
    usage_text = """# Release Checker - 使用方法

## 実行方法
1. ReleaseChecker.exe をダブルクリックして起動
2. GUIで設定を行い、スキャンを実行

## ファイル説明
- ReleaseChecker.exe: メインアプリケーション
- config.json: 設定ファイル
- README.md: 詳細説明

## システム要件
- Windows 10/11
- .NET Framework (通常は既にインストール済み)

## 注意事項
- 初回実行時にWindowsの警告が表示される場合がありますが、
  「詳細情報」→「実行」で起動できます
- セキュリティソフトによってはブロックされる場合があります
"""
    
    with open(os.path.join(package_dir, "使用方法.txt"), 'w', encoding='utf-8') as f:
        f.write(usage_text)
    
    print(f"✅ ポータブル版パッケージを作成しました: {package_dir}/")
    return package_dir

def cleanup_build_files():
    """清理构建文件"""
    print("ビルドファイルをクリーンアップ中...")
    
    cleanup_items = [
        "build_temp",
        "__pycache__",
        "*.spec"
    ]
    
    for item in cleanup_items:
        if "*" in item:
            # 处理通配符
            import glob
            for file_path in glob.glob(item):
                if os.path.exists(file_path):
                    if os.path.isdir(file_path):
                        shutil.rmtree(file_path)
                    else:
                        os.remove(file_path)
                    print(f"  🗑️  {file_path} を削除しました")
        else:
            if os.path.exists(item):
                if os.path.isdir(item):
                    shutil.rmtree(item)
                else:
                    os.remove(item)
                print(f"  🗑️  {item} を削除しました")

def main():
    """主函数"""
    print("=" * 60)
    print("Release Checker EXE パッケージビルダー")
    print("=" * 60)
    
    # 检查必要文件
    required_files = ["release_check_gui.py", "release_check.py", "config.json"]
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print(f"❌ 必要なファイルが見つかりません: {missing_files}")
        return False
    
    # 步骤1: 安装 PyInstaller
    if not install_pyinstaller():
        return False
    
    # 步骤2: 构建 EXE
    if not build_exe():
        return False
    
    # 步骤3: 创建便携版打包
    package_dir = create_portable_package()
    
    # 步骤4: 清理构建文件
    cleanup_build_files()
    
    print("\n" + "=" * 60)
    print("✅ ビルド完了!")
    print(f"📦 実行ファイル: dist/ReleaseChecker.exe")
    print(f"📁 ポータブル版: {package_dir}/")
    print("=" * 60)
    
    # 显示文件信息
    exe_path = "dist/ReleaseChecker.exe"
    if os.path.exists(exe_path):
        file_size = os.path.getsize(exe_path) / (1024 * 1024)  # MB
        print(f"📊 EXE ファイルサイズ: {file_size:.2f} MB")
    
    return True

if __name__ == "__main__":
    main()