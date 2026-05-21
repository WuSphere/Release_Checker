"""
アプリケーションパスユーティリティモジュール
アプリケーションのルートディレクトリと設定ファイルパスの取得に使用
開発環境とパッケージ後のexe環境の両方をサポート
"""

import os
import sys


def get_app_root():
    """
    アプリケーションルートディレクトリを取得
    
    Returns:
        str: アプリケーションルートディレクトリの絶対パス
    """
    # パッケージ後のexeの場合
    if getattr(sys, 'frozen', False):
        # exeファイルが存在するディレクトリを取得
        return os.path.dirname(os.path.abspath(sys.executable))
    else:
        # 開発環境：プロジェクトルートディレクトリを返す
        # 現在のファイルは utils/app_paths.py、プロジェクトルートディレクトリは上位階層
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_config_path():
    """
    設定ファイルパスを取得
    
    Returns:
        str: 設定ファイルの完全パス (settings.json優先、なければconfig.json)
    """
    app_root = get_app_root()
    
    # パッケージ後のexe環境ではsettings.jsonを優先
    if getattr(sys, 'frozen', False):
        settings_path = os.path.join(app_root, "settings.json")
        if os.path.exists(settings_path):
            return settings_path
    
    # 開発環境またはsettings.jsonが存在しない場合はconfig.jsonを使用
    return os.path.join(app_root, "config.json")


def get_csv_output_path(filename):
    """
    CSV出力ファイルの完全パスを取得
    
    Args:
        filename (str): CSVファイル名
        
    Returns:
        str: CSVファイルの完全パス
    """
    return os.path.join(get_app_root(), filename)


def ensure_config_exists():
    """
    設定ファイルの存在を確保、存在しない場合はデフォルト設定を作成
    
    Returns:
        str: 設定ファイルパス
    """
    config_path = get_config_path()
    
    if not os.path.exists(config_path):
        # デフォルト設定を作成
        if getattr(sys, 'frozen', False):
            # exe環境用のデフォルト設定 (settings.json形式)
            default_config = {
                "app_name": "ReleaseChecker",
                "version": "1.0.0", 
                "default_config": {
                    "root_dir": "",
                    "file_globs": ["*.sql", "*.txt"],
                    "recursive": True,
                    "keywords": [],
                    "folder_encoding_rules": {},
                    "output_dir": "",
                    "csv_encoding": "utf-8-sig",
                    "enable_keyword_check": True,
                    "enable_encoding_check": True
                },
                "ui_settings": {
                    "window_size": [800, 600],
                    "theme": "default"
                }
            }
        else:
            # 開発環境用のデフォルト設定 (config.json形式)
            default_config = {
                "root_dir": "",
                "file_globs": ["*.sql", "*.txt"],
                "recursive": True,
                "keywords": [],
                "folder_encoding_rules": {},
                "output_dir": "",
                "csv_encoding": "utf-8-sig",
                "enable_keyword_check": True,
                "enable_encoding_check": True
            }
        
        import json
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(default_config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"デフォルト設定ファイルの作成に失敗しました: {e}")
    
    return config_path


def get_relative_path_for_display(full_path):
    """
    表示用にアプリケーションルートディレクトリに対する相対パスを取得
    
    Args:
        full_path (str): 完全パス
        
    Returns:
        str: 相対パスまたは元のパス
    """
    try:
        app_root = get_app_root()
        if full_path.startswith(app_root):
            rel_path = os.path.relpath(full_path, app_root)
            return rel_path if rel_path != "." else ""
        return full_path
    except:
        return full_path