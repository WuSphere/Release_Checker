#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
路径解析测试脚本
用于验证exe环境下配置文件路径是否正确
"""

import os
import sys

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from utils.app_paths import get_app_root, get_config_path
from core.config_manager import ConfigManager


def test_path_resolution():
    """测试路径解析"""
    print("=" * 60)
    print("路径解析测试")
    print("=" * 60)
    
    print(f"Python 可执行文件: {sys.executable}")
    print(f"当前脚本路径: {__file__}")
    print(f"是否为打包环境: {getattr(sys, 'frozen', False)}")
    print(f"sys.argv[0]: {sys.argv[0]}")
    
    print("\n--- 路径解析结果 ---")
    app_root = get_app_root()
    config_path = get_config_path()
    
    print(f"应用根目录: {app_root}")
    print(f"配置文件路径: {config_path}")
    print(f"配置文件存在: {os.path.exists(config_path)}")
    
    print("\n--- 目录内容 ---")
    if os.path.exists(app_root):
        files = os.listdir(app_root)
        config_files = [f for f in files if f.endswith(('.json', '.config'))]
        print(f"配置相关文件: {config_files}")
    else:
        print("应用根目录不存在!")
    
    print("\n--- 配置管理器测试 ---")
    try:
        config_manager = ConfigManager()
        config = config_manager.load_config()
        print("✓ 配置加载成功!")
        print(f"配置文件实际路径: {config_manager.config_path}")
        print(f"配置键: {list(config.keys())}")
        
        # 检查是否是settings.json格式
        if 'default_config' in config:
            print("⚠️  检测到settings.json格式，但ConfigManager返回了完整结构")
        else:
            print("✓ ConfigManager正确提取了配置数据")
            
    except Exception as e:
        print(f"❌ 配置加载失败: {e}")


if __name__ == "__main__":
    test_path_resolution()