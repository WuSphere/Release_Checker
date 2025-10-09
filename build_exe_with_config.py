#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Release Checker 打包脚本
使用 PyInstaller 将应用程序打包成单个exe文件，
并将config.json包含在内
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path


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


def create_pyinstaller_command():
    """创建PyInstaller命令"""
    
    # 基本命令
    cmd = [
        'pyinstaller',
        '--onefile',                    # 打包成单个文件
        '--windowed',                   # Windows下隐藏控制台窗口
        '--noconfirm',                  # 覆盖输出目录
        '--name=ReleaseChecker',        # 可执行文件名
        '--distpath=dist',              # 输出目录
        '--workpath=build',             # 临时构建目录
    ]
    
    # 添加数据文件（配置文件）
    cmd.extend([
        '--add-data=config.json;.',     # 包含配置文件
    ])
    
    # 添加图标（如果存在）
    if os.path.exists('icon.ico'):
        cmd.extend(['--icon=icon.ico'])
    
    # 添加隐藏导入的模块
    hidden_imports = [
        'tkinter',
        'tkinter.ttk',
        'json',
        'csv',
        'threading',
        'datetime',
        'fnmatch',
        'chardet',
        'encodings.utf_8',
        'encodings.shift_jis',
        'encodings.cp932',
        'encodings.euc_jp',
        'encodings.iso2022_jp',
    ]
    
    for module in hidden_imports:
        cmd.extend(['--hidden-import', module])
    
    # 主程序文件
    cmd.append('main.py')
    
    return cmd


def run_pyinstaller():
    """运行PyInstaller"""
    cmd = create_pyinstaller_command()
    
    print("执行命令:")
    print(' '.join(cmd))
    print()
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✓ 打包成功!")
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print("❌ 打包失败!")
        print("STDOUT:", e.stdout)
        print("STDERR:", e.stderr)
        return False


def create_portable_package():
    """创建便携版包"""
    if not os.path.exists('dist/ReleaseChecker.exe'):
        print("❌ 找不到生成的exe文件")
        return False
    
    portable_dir = 'ReleaseChecker_Portable'
    
    # 创建便携版目录
    if os.path.exists(portable_dir):
        shutil.rmtree(portable_dir)
    os.makedirs(portable_dir)
    
    # 复制exe文件
    shutil.copy2('dist/ReleaseChecker.exe', portable_dir)
    
    # 复制配置文件
    if os.path.exists('config.json'):
        shutil.copy2('config.json', portable_dir)
    
    # 创建使用说明
    usage_text = """ReleaseChecker 使用方法

1. 双击 ReleaseChecker.exe 启动程序

2. 在"基本設定"标签页中:
   - 设置要扫描的根目录
   - 设置文件匹配模式（如 *.sql, *.txt）
   - 选择是否递归搜索子目录
   - 设置CSV输出编码

3. 在"キーワード設定"标签页中:
   - 添加要搜索的关键词

4. 在"エンコード設定"标签页中:
   - 设置编码检测和转换规则

5. 点击"設定を保存"保存配置

6. 点击"スキャン実行"开始扫描

生成的CSV文件将保存在exe同目录下。

注意事项:
- 首次使用请先配置各项设置
- 生成的CSV文件包含详细的扫描结果
- 支持多种日文编码的检测和转换
"""
    
    with open(os.path.join(portable_dir, '使用方法.txt'), 'w', encoding='utf-8') as f:
        f.write(usage_text)
    
    # 创建README
    readme_text = """# ReleaseChecker Portable

This is a portable version of ReleaseChecker.

## Files:
- ReleaseChecker.exe: Main application
- config.json: Configuration file
- 使用方法.txt: Usage instructions (Japanese)

## Usage:
1. Run ReleaseChecker.exe
2. Configure settings in the application
3. Click "設定を保存" to save settings
4. Click "スキャン実行" to start scanning

Generated CSV files will be saved in the same directory as the exe file.
"""
    
    with open(os.path.join(portable_dir, 'README.md'), 'w', encoding='utf-8') as f:
        f.write(readme_text)
    
    print(f"✓ 便携版创建完成: {portable_dir}/")
    return True


def main():
    """主函数"""
    print("=" * 60)
    print("Release Checker 打包脚本")
    print("=" * 60)
    
    # 检查PyInstaller
    if not check_pyinstaller():
        return
    
    # 检查必要文件
    if not os.path.exists('main.py'):
        print("❌ 找不到 main.py 文件")
        return
    
    if not os.path.exists('config.json'):
        print("⚠️  找不到 config.json 文件，将使用默认配置")
    
    print("\n开始打包...")
    
    # 清理构建目录
    clean_build_dirs()
    
    # 运行PyInstaller
    if run_pyinstaller():
        print("\n创建便携版包...")
        if create_portable_package():
            print("\n🎉 打包完成!")
            print(f"📁 可执行文件: dist/ReleaseChecker.exe")
            print(f"📦 便携版包: ReleaseChecker_Portable/")
        else:
            print("⚠️  便携版包创建失败")
    else:
        print("❌ 打包失败")


if __name__ == "__main__":
    main()