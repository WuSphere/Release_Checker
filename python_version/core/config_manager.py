"""
設定管理モジュール
設定ファイルの読み込み、保存、検証を担当
settings.json（exe環境）とconfig.json（開発環境）の両方をサポート
"""

import json
import os
import sys
from typing import Dict, Any, Optional
from utils.app_paths import get_config_path, ensure_config_exists


class ConfigManager:
    """設定マネージャー"""
    
    def __init__(self, config_path: str = None):
        self.config_path = config_path or get_config_path()
        # 設定ファイルの存在を確保
        ensure_config_exists()
        self.config = {}
        
    def load_config(self) -> Dict[str, Any]:
        """設定ファイルを読み込み"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    raw_config = json.load(f)
                
                # settings.json形式の場合、default_configを抽出
                if 'default_config' in raw_config:
                    self.config = raw_config['default_config']
                else:
                    # config.json形式の場合、そのまま使用
                    self.config = raw_config
                    
                return self.config
            else:
                return self.get_default_config()
        except Exception as e:
            raise Exception(f"設定ファイルの読み込みに失敗しました: {e}")
    
    def save_config(self, config: Dict[str, Any]) -> None:
        """設定ファイルを保存"""
        try:
            self.config = config
            
            # 保存する形式を決定（settings.jsonかconfig.jsonか）
            if getattr(sys, 'frozen', False) and self.config_path.endswith('settings.json'):
                # exe環境でsettings.jsonの場合、既存の構造を読み込んで更新
                save_config = {
                    "app_name": "ReleaseChecker",
                    "version": "1.0.0",
                    "default_config": config,
                    "ui_settings": {
                        "window_size": [800, 600],
                        "theme": "default"
                    }
                }
                
                # 既存のsettings.jsonがある場合、ui_settingsを保持
                if os.path.exists(self.config_path):
                    try:
                        with open(self.config_path, 'r', encoding='utf-8') as f:
                            existing = json.load(f)
                            if 'ui_settings' in existing:
                                save_config['ui_settings'] = existing['ui_settings']
                    except:
                        pass  # 読み込み失敗時はデフォルトを使用
            else:
                # 開発環境またはconfig.jsonの場合、直接保存
                save_config = config
            
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(save_config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            raise Exception(f"設定ファイルの保存に失敗しました: {e}")
    
    def get_default_config(self) -> Dict[str, Any]:
        """デフォルト設定を取得"""
        return {
            "root_dir": "",
            "file_globs": ["*.sql", "*.txt"],
            "recursive": True,
            "output_dir": "",
            "csv_encoding": "utf-8-sig",
            "enable_keyword_check": True,
            "enable_encoding_check": True,
            "keywords": [],
            "folder_encoding_rules": {}
        }
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """設定ファイルの形式を検証"""
        required_keys = [
            "root_dir", "file_globs", "recursive", 
            "csv_encoding", "keywords"
        ]
        
        for key in required_keys:
            if key not in config:
                return False
        
        return True
    
    def get_config(self) -> Dict[str, Any]:
        """現在の設定を取得"""
        return self.config.copy()
    
    def update_config(self, updates: Dict[str, Any]) -> None:
        """設定を更新"""
        self.config.update(updates)