"""
エンコード検出モジュール
元のrelease_check.pyから抽出されたエンコード検出機能
"""

import os
from typing import Dict, Any, Tuple


class EncodingDetector:
    """エンコード検出器"""
    
    def __init__(self):
        self.ESC = 0x1B
        self.JIS_ESC_SEQS = [
            b"\x1B(B", b"\x1B(J", b"\x1B(I",
            b"\x1B\$@", b"\x1B\$B", b"\x1B\$(D",
            b"\x1B\$A", b"\x1B\$(",
            b"\x1B.&", b"\x1B.N",
        ]
    
    def detect_bom(self, data: bytes) -> Tuple[str, float, Dict[str, str]]:
        """BOMを検出"""
        if data.startswith(b"\xFF\xFE\x00\x00"): 
            return ("UTF-32LE", 1.0, {"bom": "utf-32le"})
        if data.startswith(b"\x00\x00\xFE\xFF"): 
            return ("UTF-32BE", 1.0, {"bom": "utf-32be"})
        if data.startswith(b"\xEF\xBB\xBF"): 
            return ("utf-8-sig", 1.0, {"bom": "utf-8"})
        if data.startswith(b"\xFF\xFE"): 
            return ("UTF-16LE", 1.0, {"bom": "utf-16le"})
        if data.startswith(b"\xFE\xFF"): 
            return ("UTF-16BE", 1.0, {"bom": "utf-16be"})
        return None

    def is_iso_2022_jp(self, data: bytes) -> bool:
        """检测ISO-2022-JP"""
        if self.ESC not in data: 
            return False
        for seq in self.JIS_ESC_SEQS:
            if seq in data:
                return True
        return False

    def is_valid_utf8(self, data: bytes) -> bool:
        """检测是否为有效UTF-8"""
        try:
            data.decode("utf-8")
            return True
        except UnicodeDecodeError:
            return False

    def score_utf8(self, data: bytes) -> float:
        """UTF-8得分"""
        try:
            s = data.decode("utf-8")
        except UnicodeDecodeError:
            return 0.0
        multibyte = sum(1 for ch in s if ord(ch) > 0x7F)
        return 0.7 + 0.3 * min(1.0, multibyte / max(1, len(s)))

    def score_eucjp(self, data: bytes) -> float:
        """EUC-JP得分"""
        i, valid, kana, g2 = 0, 0, 0, 0
        n = len(data)
        while i < n:
            b = data[i]
            if b <= 0x7F:
                i += 1
                continue
            if b == 0x8E and i + 1 < n and (0xA1 <= data[i+1] <= 0xDF):
                valid += 1
                kana += 1
                i += 2
                continue
            if b == 0x8F and i + 2 < n and (0xA1 <= data[i+1] <= 0xFE) and (0xA1 <= data[i+2] <= 0xFE):
                valid += 1
                g2 += 1
                i += 3
                continue
            if (0xA1 <= b <= 0xFE) and i + 1 < n and (0xA1 <= data[i+1] <= 0xFE):
                valid += 1
                i += 2
                continue
            i += 1
        return min(1.0, (valid*2 + kana + g2*2) / max(4, n/16))

    def score_sjis_and_cp932(self, data: bytes) -> Dict[str, float]:
        """Shift_JIS和CP932得分"""
        i, valid, hankana = 0, 0, 0
        cp932_hint = 0
        n = len(data)
        while i < n:
            b = data[i]
            if b <= 0x7F or 0xA1 <= b <= 0xDF:
                if 0xA1 <= b <= 0xDF: 
                    hankana += 1
                i += 1
                continue
            if (0x81 <= b <= 0x9F) or (0xE0 <= b <= 0xFC):
                if i + 1 < n:
                    t = data[i+1]
                    if (0x40 <= t <= 0x7E) or (0x80 <= t <= 0xFC):
                        valid += 1
                        if t == 0x80:
                            cp932_hint += 2
                        i += 2
                        continue
            if b in (0x80, 0xA0):
                cp932_hint += 1
            i += 1
        base = min(1.0, (valid*2 + hankana) / max(4, n/16))
        return {
            "sjis": base,
            "cp932": min(1.0, base + min(0.2, cp932_hint * 0.05)),
            "evidence_hankana": hankana,
            "evidence_cp932_hint": cp932_hint,
        }

    def guess_encoding_jp(self, data: bytes) -> Dict[str, Any]:
        """日语编码检测主函数"""
        if not data:
            return {"encoding": "ASCII", "confidence": 1.0, "evidence": {"empty": True}}
        
        bom = self.detect_bom(data)
        if bom:
            enc, conf, ev = bom
            return {"encoding": enc, "confidence": conf, "evidence": ev}
        
        if self.is_iso_2022_jp(data):
            return {"encoding": "ISO-2022-JP", "confidence": 0.95, "evidence": {"esc": True}}
        
        if self.is_valid_utf8(data):
            return {"encoding": "UTF-8", "confidence": self.score_utf8(data), "evidence": {"utf8_valid": True}}
        
        euc_score = self.score_eucjp(data)
        sj = self.score_sjis_and_cp932(data)
        candidates = [("EUC-JP", euc_score), ("Shift_JIS", sj["sjis"]), ("CP932", sj["cp932"])]
        best_enc, best_score = max(candidates, key=lambda x: x[1])
        
        return {
            "encoding": best_enc,
            "confidence": round(best_score, 3),
            "evidence": {"euc": euc_score, "sjis": sj["sjis"], "cp932": sj["cp932"],
                         "hankana": sj["evidence_hankana"], "cp932_hint": sj["evidence_cp932_hint"]}
        }

    def read_text_with_detect(self, path: str) -> Tuple[str, Dict[str, Any]]:
        """读取文件并检测编码"""
        with open(path, "rb") as f:
            raw = f.read()
        
        det = self.guess_encoding_jp(raw)
        enc = det["encoding"]
        
        enc_map = {
            "CP932": "cp932",
            "Shift_JIS": "shift_jis",
            "EUC-JP": "euc_jp",
            "ISO-2022-JP": "iso2022_jp",
            "UTF-8": "utf-8",
            "utf-8-sig": "utf-8-sig",
            "UTF-16LE": "utf-16le", "UTF-16BE": "utf-16be",
            "UTF-32LE": "utf-32le", "UTF-32BE": "utf-32be",
            "ASCII": "ascii",
        }
        
        py_enc = enc_map.get(enc, enc.lower())
        
        try:
            text = raw.decode(py_enc)
        except Exception:
            if enc == "utf-8-sig":
                try:
                    text = raw.decode("utf-8")
                except Exception:
                    text = raw.decode("utf-8", errors="replace")
                    det["note"] = f"decoded with errors=replace via utf-8"
            else:
                text = raw.decode(py_enc, errors="replace")
                det["note"] = f"decoded with errors=replace via {py_enc}"
        
        return text, det

    def check_encoding_compliance(self, file_path: str, folder_encoding_rules: Dict[str, str]) -> Dict[str, Any]:
        """检查编码合规性"""
        normalized_path = os.path.normpath(file_path)
        detected_encoding = None
        expected_encoding = None
        
        matching_rules = []
        for folder_pattern, encoding in folder_encoding_rules.items():
            folder_pattern_norm = os.path.normpath(folder_pattern)
            if folder_pattern_norm in normalized_path:
                matching_rules.append((folder_pattern, encoding, len(folder_pattern)))
        
        if matching_rules:
            matching_rules.sort(key=lambda x: x[2], reverse=True)
            expected_encoding = matching_rules[0][1]
            matched_folder = matching_rules[0][0]
        else:
            return {
                "compliant": True,
                "expected_encoding": None,
                "detected_encoding": None,
                "matched_folder": None,
                "note": "No encoding rule defined for this path"
            }
        
        try:
            with open(file_path, "rb") as f:
                raw_data = f.read()
            detection_result = self.guess_encoding_jp(raw_data)
            detected_encoding = detection_result.get("encoding")
        except Exception as e:
            return {
                "compliant": False,
                "expected_encoding": expected_encoding,
                "detected_encoding": None,
                "matched_folder": matched_folder,
                "note": f"Error reading file: {e}"
            }
        
        def normalize_encoding(enc):
            if not enc:
                return None
            enc_lower = enc.lower().replace(" ", "-").replace("_", "-")
            enc_map = {
                "utf-8": "utf-8",
                "utf8": "utf-8",
                "utf-8-bom": "utf-8-bom",
                "utf8-bom": "utf-8-bom",
                "utf-8-sig": "utf-8-bom",
                "utf8-sig": "utf-8-bom",
                "shift-jis": "shift_jis",
                "shift_jis": "shift_jis",
                "sjis": "shift_jis",
                "cp932": "cp932",
                "euc-jp": "euc-jp",
                "eucjp": "euc-jp",
                "iso-2022-jp": "iso-2022-jp"
            }
            return enc_map.get(enc_lower, enc_lower)
        
        expected_norm = normalize_encoding(expected_encoding)
        detected_norm = normalize_encoding(detected_encoding)
        
        compliant = expected_norm == detected_norm
        
        return {
            "compliant": compliant,
            "expected_encoding": expected_encoding,
            "detected_encoding": detected_encoding,
            "matched_folder": matched_folder,
            "note": "OK" if compliant else f"Encoding mismatch: expected {expected_encoding}, got {detected_encoding}"
        }