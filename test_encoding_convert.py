#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
编码转换功能测试脚本
"""

import sys
import os

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from core.encoding_converter import EncodingConverter

def test_encoding_converter():
    """测试编码转换器"""
    print("🔧 编码转换器功能测试")
    print("=" * 50)
    
    try:
        converter = EncodingConverter()
        print("✓ EncodingConverter 实例创建成功")
        
        # 测试编码标准化
        test_encodings = [
            "utf-8-bom",
            "shift_jis", 
            "cp932",
            "utf-8"
        ]
        
        print("\n📝 编码标准化测试:")
        for encoding in test_encodings:
            normalized = converter.normalize_encoding_for_python(encoding)
            display = converter.get_display_name(encoding)
            print(f"  {encoding} → {normalized} (表示: {display})")
        
        print("\n✅ 编码转换器基本功能正常")
        return True
        
    except Exception as e:
        print(f"❌ 编码转换器测试失败: {e}")
        return False

def show_current_config():
    """显示当前配置信息"""
    print("\n📋 当前配置信息")
    print("=" * 50)
    
    try:
        from core.config_manager import ConfigManager
        
        config_manager = ConfigManager()
        config = config_manager.load_config()
        
        print(f"📁 目标目录: {config.get('root_dir', 'None')}")
        print(f"📤 输出目录: {config.get('output_dir', 'None')}")
        print(f"🔍 关键词检查: {config.get('enable_keyword_check', False)}")
        print(f"🈳 编码检查: {config.get('enable_encoding_check', False)}")
        
        keywords = config.get('keywords', [])
        print(f"🔑 关键词 ({len(keywords)} 个): {keywords}")
        
        encoding_rules = config.get('folder_encoding_rules', {})
        print(f"🈚 编码规则 ({len(encoding_rules)} 个):")
        for folder, encoding in encoding_rules.items():
            print(f"  📁 {folder} → {encoding}")
        
        # 检查编码转换是否可用
        if config.get('output_dir') and encoding_rules:
            print("\n✅ 编码转换功能可用")
        else:
            print("\n⚠️  编码转换需要设置:")
            if not config.get('output_dir'):
                print("  - 出力ディレクトリが必要")
            if not encoding_rules:
                print("  - エンコードルールが必要")
        
        return True
        
    except Exception as e:
        print(f"❌ 配置加载失败: {e}")
        return False

def main():
    """主函数"""
    print("🔧 Release Checker 编码转换功能测试")
    print()
    
    success = True
    
    # 测试编码转换器
    if not test_encoding_converter():
        success = False
    
    # 显示当前配置
    if not show_current_config():
        success = False
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 编码转换功能准备就绪！")
        print("\n使用方法:")
        print("1. 启动应用: python main.py")
        print("2. 在'基本設定'标签页设置目标目录和输出目录")
        print("3. 在'エンコード設定'标签页添加编码规则")
        print("4. 点击'エンコード変換'按钮执行转换")
    else:
        print("❌ 测试失败，请检查错误信息")

if __name__ == "__main__":
    main()