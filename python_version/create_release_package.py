#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Release Checker 发布包创建脚本
创建包含 exe 和 settings.json 的 zip 发布包
"""

import os
import sys
import shutil
import subprocess
import zipfile
from pathlib import Path
from datetime import datetime


def check_pyinstaller():
    """检查PyInstaller是否已安装"""
    try:
        import PyInstaller
        print(f"✓ PyInstaller 已安装 (版本: {PyInstaller.__version__})")
        return True
    except ImportError:
        print("❌ PyInstaller 未安装")
        print("请运行以下命令安装: pip install pyinstaller")
        return False


def clean_build_dirs():
    """清理构建目录"""
    dirs_to_clean = ['build', 'dist', '__pycache__']
    
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            print(f"清理目录: {dir_name}")
            shutil.rmtree(dir_name)
    
    # 清理 .spec 文件
    for spec_file in Path('.').glob('*.spec'):
        print(f"删除文件: {spec_file}")
        spec_file.unlink()


def build_exe():
    """构建 exe 文件"""
    print("正在构建 exe 文件...")
    
    # 确保 settings.json 存在
    if not os.path.exists('settings.json'):
        print("settings.json 不存在，正在创建...")
        create_settings_json()
    
    # PyInstaller 命令
    cmd = [
        'pyinstaller',
        '--onefile',                    # 打包成单个文件
        '--windowed',                   # Windows下隐藏控制台窗口
        '--noconfirm',                  # 覆盖输出目录
        '--name=ReleaseChecker',        # 可执行文件名
        '--distpath=dist',              # 输出目录
        '--workpath=build',             # 临时构建目录
        '--add-data=settings.json;.',   # 包含配置文件
    ]
    
    # 添加隐藏导入的模块
    hidden_imports = [
        'tkinter', 'tkinter.ttk', 'json', 'csv', 'threading', 'datetime',
        'fnmatch', 'chardet', 'encodings.utf_8', 'encodings.shift_jis',
        'encodings.cp932', 'encodings.euc_jp', 'encodings.iso2022_jp',
    ]
    
    for module in hidden_imports:
        cmd.extend(['--hidden-import', module])
    
    # 主程序文件
    cmd.append('main.py')
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✓ exe 构建成功!")
        return True
    except subprocess.CalledProcessError as e:
        print("❌ exe 构建失败!")
        print("STDERR:", e.stderr)
        return False


def create_settings_json():
    """创建 settings.json 文件（基于 config.json）"""
    settings_content = {
        "app_name": "ReleaseChecker",
        "version": "1.0.0",
        "default_config": {
            "root_dir": "",
            "file_globs": ["*.sql", "*.txt"],
            "recursive": True,
            "output_dir": "",
            "csv_encoding": "utf-8-sig",
            "enable_keyword_check": True,
            "enable_encoding_check": True,
            "keywords": [],
            "folder_encoding_rules": {}
        },
        "ui_settings": {
            "window_size": [800, 600],
            "theme": "default"
        }
    }
    
    # 如果存在 config.json，使用其内容作为默认配置
    if os.path.exists('config.json'):
        import json
        try:
            with open('config.json', 'r', encoding='utf-8') as f:
                config_data = json.load(f)
                settings_content["default_config"].update(config_data)
        except Exception as e:
            print(f"⚠️  读取 config.json 失败: {e}")
    
    # 写入 settings.json
    import json
    with open('settings.json', 'w', encoding='utf-8') as f:
        json.dump(settings_content, f, indent=4, ensure_ascii=False)
    
    print("✓ settings.json 创建完成")


def create_release_zip():
    """创建发布 zip 包"""
    # 检查必要文件
    exe_path = 'dist/ReleaseChecker.exe'
    if not os.path.exists(exe_path):
        print("❌ 找不到 exe 文件")
        return False
    
    if not os.path.exists('settings.json'):
        print("❌ 找不到 settings.json 文件")
        return False
    
    # 创建 zip 文件名（包含时间戳）
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_filename = f"ReleaseChecker_v1.0_{timestamp}.zip"
    
    print(f"正在创建发布包: {zip_filename}")
    
    # 创建 zip 文件
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # 添加 exe 文件
        zipf.write(exe_path, 'ReleaseChecker.exe')
        print("  ✓ 添加 ReleaseChecker.exe")
        
        # 添加 settings.json
        zipf.write('settings.json', 'settings.json')
        print("  ✓ 添加 settings.json")
        
        # 添加使用说明
        readme_content = """# ReleaseChecker v1.0

## 使用方法

1. 解压此压缩包到任意目录
2. 双击 ReleaseChecker.exe 启动程序
3. 在程序界面中配置扫描设置
4. 点击"設定を保存"保存配置
5. 点击"スキャン実行"开始扫描

## 文件说明

- `ReleaseChecker.exe`: 主程序文件
- `settings.json`: 配置文件，包含默认设置

## 功能特性

- 文件内容关键词搜索
- 文件编码检测和转换
- 支持多种日文编码
- CSV 结果导出
- 可配置的扫描规则

## 注意事项

- 首次使用请先配置扫描目录和关键词
- 生成的 CSV 文件将保存在程序同目录下
- 支持递归搜索子目录
- 可自定义文件匹配模式

---
Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
        
        zipf.writestr('README.md', readme_content)
        print("  ✓ 添加 README.md")
    
    print(f"✓ 发布包创建完成: {zip_filename}")
    print(f"📦 文件大小: {os.path.getsize(zip_filename) / 1024 / 1024:.2f} MB")
    
    return True


def main():
    """主函数"""
    print("=" * 60)
    print("Release Checker 发布包创建工具")
    print("=" * 60)
    
    # 检查必要文件
    if not os.path.exists('main.py'):
        print("❌ 找不到 main.py 文件")
        return
    
    # 检查PyInstaller
    if not check_pyinstaller():
        return
    
    try:
        # 步骤1: 清理构建目录
        print("\n[1/4] 清理构建目录...")
        clean_build_dirs()
        
        # 步骤2: 构建 exe
        print("\n[2/4] 构建 exe 文件...")
        if not build_exe():
            return
        
        # 步骤3: 创建 settings.json
        print("\n[3/4] 创建 settings.json...")
        create_settings_json()
        
        # 步骤4: 创建发布 zip 包
        print("\n[4/4] 创建发布包...")
        if create_release_zip():
            print("\n🎉 发布包创建完成!")
            print("📁 包含文件:")
            print("   - ReleaseChecker.exe")
            print("   - settings.json")
            print("   - README.md")
        else:
            print("❌ 发布包创建失败")
            
    except KeyboardInterrupt:
        print("\n❌ 用户取消操作")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")


if __name__ == "__main__":
    main()