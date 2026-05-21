"""
编码转换模块
处理文件编码转换功能
"""

import os
import shutil
from typing import Dict, Any, List, Callable, Optional

from .encoding_detector import EncodingDetector
from .scanner import FileScanner


class EncodingConverter:
    """编码转换器"""
    
    def __init__(self):
        self.encoding_detector = EncodingDetector()
        self.scanner = FileScanner()
    
    def normalize_encoding_for_python(self, encoding_name: str) -> str:
        """将编码名称标准化为Python可识别的格式"""
        if not encoding_name:
            return encoding_name
        
        mapping = {
            "utf-8-bom": "utf-8-sig",
            "utf8-bom": "utf-8-sig", 
            "utf-8 bom": "utf-8-sig",
            "utf8 bom": "utf-8-sig",
            "utf-8-sig": "utf-8-sig",
            "shift_jis": "shift_jis",
            "shift-jis": "shift_jis",
            "sjis": "shift_jis",
            "cp932": "cp932",
            "euc-jp": "euc-jp",
            "eucjp": "euc-jp",
            "utf-8": "utf-8",
            "utf8": "utf-8"
        }
        
        return mapping.get(encoding_name.lower(), encoding_name)
    
    def get_display_name(self, encoding_name: str) -> str:
        """获取编码的显示名称"""
        if not encoding_name:
            return encoding_name
            
        display_mapping = {
            "utf-8-sig": "UTF-8 BOM",
            "utf-8": "UTF-8",
            "shift_jis": "Shift_JIS",
            "cp932": "CP932",
            "euc-jp": "EUC-JP"
        }
        
        return display_mapping.get(encoding_name.lower(), encoding_name)
    
    def fix_encoding_issues(self, cfg: Dict[str, Any], progress_callback: Optional[Callable] = None) -> List[Dict[str, str]]:
        """
        修复编码问题
        
        Args:
            cfg: 配置字典
            progress_callback: 进度回调函数
            
        Returns:
            List[Dict]: 转换结果列表
        """
        root = cfg["root_dir"]
        output_dir = cfg["output_dir"]
        globs = cfg.get("file_globs", ["*"])
        recursive = bool(cfg.get("recursive", True))
        folder_encoding_rules = cfg.get("folder_encoding_rules", {})
        
        if not folder_encoding_rules:
            raise ValueError("エンコードルールが設定されていません")
        
        root_abs = os.path.abspath(root)
        output_abs = os.path.abspath(output_dir)
        
        if root_abs == output_abs:
            raise ValueError("対象ディレクトリと出力先ディレクトリが同じです")
        
        if output_abs.startswith(root_abs + os.sep):
            raise ValueError("出力先ディレクトリが対象ディレクトリの中にあります")
        
        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception as e:
            raise ValueError(f"出力ディレクトリを作成できません: {e}")
        
        # 获取文件列表
        file_list = self.scanner.get_file_list(root, globs, recursive)
        total_files = len(file_list)
        
        results = []
        
        for i, file_path in enumerate(file_list):
            try:
                # 进度更新
                if progress_callback:
                    progress_callback(i, total_files, f"変換中... {os.path.basename(file_path)}")
                    
                # 读取文件并检测编码
                text, det = self.encoding_detector.read_text_with_detect(file_path)
                current_encoding = det.get("encoding")
                
                # 检查编码合规性
                encoding_check = self.encoding_detector.check_encoding_compliance(file_path, folder_encoding_rules)
                expected_encoding = encoding_check.get("expected_encoding")
                
                # 计算输出路径
                rel_path = os.path.relpath(file_path, root)
                output_file_path = os.path.join(output_dir, rel_path)
                
                output_file_dir = os.path.dirname(output_file_path)
                os.makedirs(output_file_dir, exist_ok=True)
                
                if expected_encoding and not encoding_check.get("compliant", True):
                    # 需要转换编码
                    try:
                        python_current_encoding = self.normalize_encoding_for_python(current_encoding)
                        python_target_encoding = self.normalize_encoding_for_python(expected_encoding)
                        
                        # 读取文件内容
                        with open(file_path, 'r', encoding=python_current_encoding) as f:
                            content = f.read()
                        
                        # 处理Shift_JIS编码的特殊字符
                        if python_target_encoding.lower() in ['shift_jis', 'cp932']:
                            content = self._handle_sjis_encoding(content, python_target_encoding)
                        
                        # 保存转换后的文件
                        with open(output_file_path, 'w', encoding=python_target_encoding) as f:
                            f.write(content)
                        
                        results.append({
                            "元ファイルパス": file_path,
                            "新ファイルパス": output_file_path,
                            "元エンコード": self.get_display_name(current_encoding),
                            "新エンコード": self.get_display_name(expected_encoding),
                            "変更結果": "変換成功",
                            "エラー内容": ""
                        })
                        
                    except Exception as e:
                        # 转换失败，复制原文件
                        shutil.copy2(file_path, output_file_path)
                        results.append({
                            "元ファイルパス": file_path,
                            "新ファイルパス": output_file_path,
                            "元エンコード": self.get_display_name(current_encoding),
                            "新エンコード": self.get_display_name(expected_encoding),
                            "変更結果": "変換失敗（コピー）",
                            "エラー内容": str(e)
                        })
                else:
                    # 不需要转换
                    results.append({
                        "元ファイルパス": file_path,
                        "新ファイルパス": "スキップ（問題なし）",
                        "元エンコード": self.get_display_name(current_encoding),
                        "新エンコード": self.get_display_name(current_encoding),
                        "変更結果": "変換不要（スキップ）",
                        "エラー内容": ""
                    })
                    
            except Exception as e:
                results.append({
                    "元ファイルパス": file_path,
                    "新ファイルパス": "",
                    "元エンコード": "",
                    "新エンコード": "",
                    "変更結果": "処理失敗",
                    "エラー内容": str(e)
                })
        
        if len(file_list) == 0:
            raise ValueError("処理対象のファイルが見つかりませんでした")
        
        return results
    
    def _handle_sjis_encoding(self, content: str, target_encoding: str) -> str:
        """处理Shift_JIS编码的特殊字符"""
        try:
            # 测试是否可以直接编码
            content.encode(target_encoding)
            return content
        except UnicodeEncodeError:
            # 定义字符替换映射
            char_replacements = {
                '\xa0': ' ',      # ノーブレークスペース → 通常スペース
                '\u2013': '-',    # エンダッシュ → ハイフン
                '\u2014': '-',    # エムダッシュ → ハイフン
                '\u2018': "'",    # 左シングルクォート → アポストロフィ
                '\u2019': "'",    # 右シングルクォート → アポストロフィ
                '\u201c': '"',    # 左ダブルクォート → ダブルクォート
                '\u201d': '"',    # 右ダブルクォート → ダブルクォート
                '\u2026': '...',  # 省略記号 → ドット3つ
            }
            
            # 执行字符替换
            for unicode_char, replacement in char_replacements.items():
                content = content.replace(unicode_char, replacement)
            
            try:
                # 再次测试编码
                content.encode(target_encoding)
                return content
            except UnicodeEncodeError:
                # 如果还是失败，使用错误替换模式
                return content.encode(target_encoding, errors='replace').decode(target_encoding)
    
    def write_fix_csv(self, rows: List[Dict[str, str]], csv_path: str, csv_encoding: str = "utf-8-sig"):
        """写入编码转换结果CSV"""
        import csv
        from datetime import datetime
        
        def get_relative_path_for_fix(full_path, root_dir):
            try:
                if root_dir and full_path.startswith(root_dir):
                    rel_path = os.path.relpath(full_path, root_dir)
                    return rel_path if rel_path != "." else ""
                return full_path
            except:
                return full_path
        
        # 推断根目录
        root_dir = ""
        if rows:
            first_path = rows[0].get("元ファイルパス", "")
            if first_path:
                for r in rows:
                    path = r.get("元ファイルパス", "")
                    if path:
                        try:
                            common = os.path.commonpath([first_path, path])
                            if not root_dir or len(common) < len(root_dir):
                                root_dir = common
                        except:
                            pass
        
        # 分类结果
        converted_files = [r for r in rows if r.get("変更結果") == "変換成功"]
        failed_files = [r for r in rows if r.get("変更結果") == "変換失敗（コピー）"]
        skipped_files = [r for r in rows if r.get("変更結果") == "変換不要（スキップ）"]
        error_files = [r for r in rows if r.get("変更結果") == "処理失敗"]
        
        with open(csv_path, "w", newline="", encoding=csv_encoding) as f:
            writer = csv.DictWriter(f, fieldnames=[
                "カテゴリ","元ファイル相対パス","新ファイル相対パス","元エンコード","新エンコード","処理結果","エラー詳細"
            ])
            
            # 总结信息
            writer.writerow({
                "カテゴリ": "📊 総括情報",
                "元ファイル相対パス": f"総処理件数: {len(rows)}件",
                "新ファイル相対パス": "",
                "元エンコード": "",
                "新エンコード": "",
                "処理結果": "",
                "エラー詳細": ""
            })
            writer.writerow({
                "カテゴリ": "📊 総括情報",
                "元ファイル相対パス": f"変換成功: {len(converted_files)}件",
                "新ファイル相対パス": "",
                "元エンコード": "",
                "新エンコード": "",
                "処理結果": "",
                "エラー詳細": ""
            })
            writer.writerow({
                "カテゴリ": "📊 総括情報",
                "元ファイル相対パス": f"変換失敗: {len(failed_files)}件",
                "新ファイル相対パス": "",
                "元エンコード": "",
                "新エンコード": "",
                "処理結果": "",
                "エラー詳細": ""
            })
            writer.writerow({
                "カテゴリ": "📊 総括情報",
                "元ファイル相対パス": f"スキップ: {len(skipped_files)}件",
                "新ファイル相対パス": "",
                "元エンコード": "",
                "新エンコード": "",
                "処理結果": "",
                "エラー詳細": ""
            })
            writer.writerow({
                "カテゴリ": "📊 総括情報",
                "元ファイル相対パス": f"エラー: {len(error_files)}件",
                "新ファイル相対パス": "",
                "元エンコード": "",
                "新エンコード": "",
                "処理結果": "",
                "エラー詳細": ""
            })
            writer.writerow({
                "カテゴリ": "📊 総括情報",
                "元ファイル相対パス": f"成功率: {len(converted_files)/len(rows)*100:.1f}%" if rows else "成功率: 0%",
                "新ファイル相対パス": "",
                "元エンコード": "",
                "新エンコード": "",
                "処理結果": "",
                "エラー詳細": ""
            })
            writer.writerow({
                "カテゴリ": "📊 総括情報",
                "元ファイル相対パス": f"処理日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                "新ファイル相対パス": "",
                "元エンコード": "",
                "新エンコード": "",
                "処理結果": "",
                "エラー詳細": ""
            })
            
            # 空行
            writer.writerow({})
            
            # 详细结果标题
            writer.writerow({
                "カテゴリ": "📋 詳細処理結果",
                "元ファイル相対パス": "元ファイルの相対パス",
                "新ファイル相対パス": "新ファイルの相対パス", 
                "元エンコード": "変換前エンコード",
                "新エンコード": "変換後エンコード",
                "処理結果": "処理ステータス",
                "エラー詳細": "エラー内容・備考"
            })
            
            # 详细结果
            all_files = converted_files + failed_files + skipped_files + error_files
            
            for r in all_files:
                orig_rel = get_relative_path_for_fix(r.get("元ファイルパス", ""), root_dir)
                new_rel = get_relative_path_for_fix(r.get("新ファイルパス", ""), root_dir)
                
                # 根据结果设置图标
                if r.get("変更結果") == "変換成功":
                    category_icon = "✅ 成功"
                elif r.get("変更結果") == "変換失敗（コピー）":
                    category_icon = "❌ 失敗"
                elif r.get("変更結果") == "変換不要（スキップ）":
                    category_icon = "⚪ スキップ"
                else:
                    category_icon = "⚠️ エラー"
                
                writer.writerow({
                    "カテゴリ": category_icon,
                    "元ファイル相対パス": orig_rel,
                    "新ファイル相対パス": new_rel,
                    "元エンコード": r.get("元エンコード", ""),
                    "新エンコード": r.get("新エンコード", ""),
                    "処理結果": r.get("変更結果", ""),
                    "エラー詳細": r.get("エラー内容", "")
                })