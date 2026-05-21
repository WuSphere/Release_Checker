"""
关键词检查模块
"""

import re
from typing import List, Dict, Any


class KeywordChecker:
    """关键词检查器"""
    
    def __init__(self):
        self.keywords = []
    
    def set_keywords(self, keywords: List[str]):
        """设置关键词列表"""
        self.keywords = [str(keyword) for keyword in keywords]
    
    def check_keywords(self, text: str, target_keywords: List[str] = None) -> Dict[str, Any]:
        """
        检查文本中的关键词
        
        Args:
            text: 要检查的文本
            target_keywords: 目标关键词列表，如果为None则使用实例的关键词
            
        Returns:
            Dict: 检查结果
        """
        if target_keywords is None:
            target_keywords = self.keywords
        
        found_codes = {}
        missing_codes = []
        
        for keyword in target_keywords:
            pattern = r'(?<!\d)' + re.escape(str(keyword)) + r'(?!\d)'
            matches = re.findall(pattern, text)
            if matches:
                found_codes[keyword] = len(matches)
            else:
                missing_codes.append(keyword)
        
        return {
            "found_codes": found_codes,
            "missing_codes": missing_codes,
            "all_found": len(missing_codes) == 0,
            "is_compliant": len(found_codes) == 0,
            "total_required": len(target_keywords),
            "total_found": len(found_codes)
        }