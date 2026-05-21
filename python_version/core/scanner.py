"""
ファイルスキャンモジュール
ファイルの走査と基本情報収集を担当
"""

import os
import fnmatch
from typing import List, Iterator, Dict, Any, Callable, Optional


class FileScanner:
    """ファイルスキャナー"""
    
    def __init__(self):
        self.total_files = 0
        self.processed_files = 0
        
    def iter_files(self, root: str, patterns: List[str], recursive: bool = True) -> Iterator[str]:
        """
        ファイルを走査
        
        Args:
            root: ルートディレクトリ
            patterns: ファイルパターンリスト (例: ['*.sql', '*.txt'])
            recursive: 再帰的に検索するかどうか
            
        Yields:
            str: ファイルの完全パス
        """
        if recursive:
            for base, _, files in os.walk(root):
                for name in files:
                    if any(fnmatch.fnmatch(name, pat) for pat in patterns):
                        yield os.path.join(base, name)
        else:
            for name in os.listdir(root):
                full = os.path.join(root, name)
                if os.path.isfile(full) and any(fnmatch.fnmatch(name, pat) for pat in patterns):
                    yield full
    
    def get_file_list(self, root: str, patterns: List[str], recursive: bool = True) -> List[str]:
        """
        ファイルリストを取得
        
        Args:
            root: ルートディレクトリ
            patterns: ファイルパターンリスト
            recursive: 再帰的に検索するかどうか
            
        Returns:
            List[str]: ファイルパスリスト
        """
        return list(self.iter_files(root, patterns, recursive))
    
    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """
        ファイルの基本情報を取得
        
        Args:
            file_path: ファイルパス
            
        Returns:
            Dict[str, Any]: ファイル情報辞書
        """
        try:
            stat = os.stat(file_path)
            return {
                "path": file_path,
                "name": os.path.basename(file_path),
                "size": stat.st_size,
                "modified": stat.st_mtime,
                "exists": True
            }
        except Exception as e:
            return {
                "path": file_path,
                "name": os.path.basename(file_path) if file_path else "",
                "size": 0,
                "modified": 0,
                "exists": False,
                "error": str(e)
            }
    
    def scan_directory(self, 
                      root: str, 
                      patterns: List[str], 
                      recursive: bool = True,
                      progress_callback: Optional[Callable[[int, int, str], None]] = None) -> List[Dict[str, Any]]:
        """
        ディレクトリをスキャンしてファイル情報を収集
        
        Args:
            root: ルートディレクトリ
            patterns: ファイルパターンリスト
            recursive: 再帰的に検索するかどうか
            progress_callback: 進捗コールバック関数
            
        Returns:
            List[Dict[str, Any]]: ファイル情報リスト
        """
        # 進捗計算用にファイルリストを先に取得
        file_list = self.get_file_list(root, patterns, recursive)
        self.total_files = len(file_list)
        self.processed_files = 0
        
        results = []
        
        for i, file_path in enumerate(file_list):
            if progress_callback:
                progress_callback(i, self.total_files, f"ファイルをスキャン中: {os.path.basename(file_path)}")
            
            file_info = self.get_file_info(file_path)
            results.append(file_info)
            self.processed_files += 1
        
        return results
    
    def validate_directory(self, directory: str) -> tuple[bool, str]:
        """
        ディレクトリの有効性を検証
        
        Args:
            directory: ディレクトリパス
            
        Returns:
            tuple[bool, str]: (有効かどうか, エラーメッセージ)
        """
        if not directory:
            return False, "ディレクトリパスが空です"
        
        if not os.path.exists(directory):
            return False, "ディレクトリが存在しません"
        
        if not os.path.isdir(directory):
            return False, "パスがディレクトリではありません"
        
        if not os.access(directory, os.R_OK):
            return False, "読み取り権限がありません"
        
        return True, ""