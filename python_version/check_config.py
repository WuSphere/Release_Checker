#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
設定チェックスクリプト
config.json内のキーワードとエンコードルールが正しく読み込まれているかチェック
"""

import json
import os

def check_config():
    """設定ファイルをチェック"""
    config_path = "config.json"
    
    if not os.path.exists(config_path):
        print("❌ config.json ファイルが存在しません")
        return False
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        print("🔍 設定ファイル内容チェック")
        print("=" * 50)
        
        # 基本設定
        print(f"📁 対象ディレクトリ: {config.get('root_dir', 'None')}")
        print(f"📄 ファイルパターン: {config.get('file_globs', [])}")
        print(f"🔄 再帰検索: {config.get('recursive', False)}")
        print(f"📤 出力ディレクトリ: {config.get('output_dir', 'None')}")
        print(f"📝 CSVエンコード: {config.get('csv_encoding', 'None')}")
        
        # 功能开关
        print(f"🔍 关键词检查: {config.get('enable_keyword_check', False)}")
        print(f"🈳 编码检查: {config.get('enable_encoding_check', False)}")
        
        # 关键词
        keywords = config.get('keywords', [])
        print(f"\n🔑 关键词设置 ({len(keywords)} 个):")
        if keywords:
            for i, keyword in enumerate(keywords, 1):
                print(f"  {i}. {keyword}")
        else:
            print("  (无关键词)")
        
        # 编码规则
        encoding_rules = config.get('folder_encoding_rules', {})
        print(f"\n🈚 编码规则 ({len(encoding_rules)} 个):")
        if encoding_rules:
            for folder, encoding in encoding_rules.items():
                print(f"  📁 {folder} → {encoding}")
        else:
            print("  (无编码规则)")
        
        print("\n" + "=" * 50)
        
        # 验证
        if keywords and encoding_rules:
            print("✅ 配置文件包含关键词和编码规则")
            return True
        elif keywords:
            print("⚠️  配置文件包含关键词但缺少编码规则")
            return True
        elif encoding_rules:
            print("⚠️  配置文件包含编码规则但缺少关键词")
            return True
        else:
            print("❌ 配置文件缺少关键词和编码规则")
            return False
            
    except Exception as e:
        print(f"❌ 读取配置文件失败: {e}")
        return False

if __name__ == "__main__":
    print("📋 Release Checker 配置检查")
    print()
    success = check_config()
    print()
    if success:
        print("🎉 配置检查完成！")
    else:
        print("💡 建议: 启动应用后在相应标签页添加关键词和编码规则，然后点击'設定を保存'")