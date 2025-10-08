from __future__ import annotations
import os
import sys
import json
import csv
import fnmatch
from typing import Dict, Any, List, Tuple, Iterable
from collections import defaultdict
import re

ESC = 0x1B
JIS_ESC_SEQS = [
    b"\x1B(B", b"\x1B(J", b"\x1B(I",
    b"\x1B\$@", b"\x1B\$B", b"\x1B\$(D",
    b"\x1B\$A", b"\x1B\$(",
    b"\x1B.&", b"\x1B.N",
]

def detect_bom(data: bytes):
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

def is_iso_2022_jp(data: bytes) -> bool:
    if ESC not in data: 
        return False
    for seq in JIS_ESC_SEQS:
        if seq in data:
            return True
    return False

def is_valid_utf8(data: bytes) -> bool:
    try:
        data.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False

def score_utf8(data: bytes) -> float:
    try:
        s = data.decode("utf-8")
    except UnicodeDecodeError:
        return 0.0
    multibyte = sum(1 for ch in s if ord(ch) > 0x7F)
    return 0.7 + 0.3 * min(1.0, multibyte / max(1, len(s)))

def score_eucjp(data: bytes) -> float:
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

def score_sjis_and_cp932(data: bytes) -> Dict[str, float]:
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

def guess_encoding_jp(data: bytes) -> Dict[str, Any]:
    if not data:
        return {"encoding": "ASCII", "confidence": 1.0, "evidence": {"empty": True}}
    bom = detect_bom(data)
    if bom:
        enc, conf, ev = bom
        return {"encoding": enc, "confidence": conf, "evidence": ev}
    if is_iso_2022_jp(data):
        return {"encoding": "ISO-2022-JP", "confidence": 0.95, "evidence": {"esc": True}}
    if is_valid_utf8(data):
        return {"encoding": "UTF-8", "confidence": score_utf8(data), "evidence": {"utf8_valid": True}}
    euc_score = score_eucjp(data)
    sj = score_sjis_and_cp932(data)
    candidates = [("EUC-JP", euc_score), ("Shift_JIS", sj["sjis"]), ("CP932", sj["cp932"])]
    best_enc, best_score = max(candidates, key=lambda x: x[1])
    return {
        "encoding": best_enc,
        "confidence": round(best_score, 3),
        "evidence": {"euc": euc_score, "sjis": sj["sjis"], "cp932": sj["cp932"],
                     "hankana": sj["evidence_hankana"], "cp932_hint": sj["evidence_cp932_hint"]}
    }

def iter_files(root: str, patterns: List[str], recursive: bool):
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

def read_text_with_detect(path: str):
    with open(path, "rb") as f:
        raw = f.read()
    det = guess_encoding_jp(raw)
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

def check_keywords(text: str, target_keywords: List[str]) -> Dict[str, Any]:
    found_codes = {}
    missing_codes = []
    
    for keyword in target_keywords:
        pattern = r'(?<!\d)' + re.escape(keyword) + r'(?!\d)'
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

def check_encoding_compliance(file_path: str, folder_encoding_rules: Dict[str, str]) -> Dict[str, Any]:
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
        detection_result = guess_encoding_jp(raw_data)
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

def scan_with_config(cfg: Dict[str, Any], progress_callback=None):
    root = cfg["root_dir"]
    globs = cfg.get("file_globs", ["*"])
    recursive = bool(cfg.get("recursive", True))
    
    keywords = cfg.get("keywords", [])
    keywords = [str(keyword) for keyword in keywords]
    folder_encoding_rules = cfg.get("folder_encoding_rules", {})
    enable_keyword_check = cfg.get("enable_keyword_check", True)
    enable_encoding_check = cfg.get("enable_encoding_check", True)
    
    # ファイルリストを事前に取得してプログレス計算用
    file_list = list(iter_files(root, globs, recursive))
    total_files = len(file_list)
    
    rows = []
    for i, path in enumerate(file_list):
        try:
            # プログレス更新
            if progress_callback:
                progress_callback(i, total_files, f"処理中... {os.path.basename(path)}")
            
            text, det = read_text_with_detect(path)
            
            if enable_keyword_check and keywords:
                keyword_check = check_keywords(text, keywords)
            else:
                keyword_check = {
                    "found_codes": {}, "missing_codes": [], "all_found": True, "is_compliant": True, "total_required": 0, "total_found": 0
                }
            
            if enable_encoding_check and folder_encoding_rules:
                encoding_check = check_encoding_compliance(path, folder_encoding_rules)
            else:
                encoding_check = {
                    "compliant": True, "expected_encoding": None, "detected_encoding": det.get("encoding"), 
                    "matched_folder": None, "note": "Encoding check disabled or no rules defined"
                }
            
            rows.append({
                "path": path,
                "size_bytes": os.path.getsize(path),
                "encoding": det.get("encoding"),
                "confidence": det.get("confidence"),
                "evidence": json.dumps(det.get("evidence", {}), ensure_ascii=False),
                "note": det.get("note", ""),
                "keyword_compliant": keyword_check["is_compliant"],
                "keyword_all_found": keyword_check["all_found"],
                "keyword_found_codes": json.dumps(keyword_check["found_codes"], ensure_ascii=False),
                "keyword_missing_codes": json.dumps(keyword_check["missing_codes"], ensure_ascii=False),
                "encoding_compliant": encoding_check["compliant"],
                "expected_encoding": encoding_check["expected_encoding"],
                "matched_folder": encoding_check["matched_folder"],
                "encoding_note": encoding_check["note"],
            })
        except Exception as e:
            rows.append({
                "path": path,
                "size_bytes": os.path.getsize(path) if os.path.exists(path) else "",
                "encoding": "",
                "confidence": "",
                "evidence": "",
                "note": f"ERROR: {e}",
                "keyword_compliant": "",
                "keyword_all_found": "",
                "keyword_found_codes": "",
                "keyword_missing_codes": "",
                "encoding_compliant": "",
                "expected_encoding": "",
                "matched_folder": "",
                "encoding_note": "",
            })
    return rows

def write_csv(rows, csv_path: str, csv_encoding: str = "cp932-sig"):
    def get_display_encoding_name(encoding_name):
        if not encoding_name:
            return encoding_name
            
        display_mapping = {
            "utf-8-sig": "UTF-8 BOM",
            "utf-8": "UTF-8",
            "shift_jis": "Shift_JIS",
            "cp932": "CP932",
            "euc-jp": "EUC-JP",
            "iso-2022-jp": "ISO-2022-JP"
        }
        
        return display_mapping.get(encoding_name.lower(), encoding_name)
    
    def get_relative_path(full_path, root_dir):
        """ルートディレクトリからの相対パスを取得"""
        try:
            if root_dir and full_path.startswith(root_dir):
                rel_path = os.path.relpath(full_path, root_dir)
                return rel_path if rel_path != "." else ""
            return full_path
        except:
            return full_path
    
    # ルートディレクトリを取得（最初の行から推測）
    root_dir = ""
    if rows:
        first_path = rows[0].get("path", "")
        if first_path:
            # 共通のルートディレクトリを見つける
            for r in rows:
                path = r.get("path", "")
                if path:
                    common = os.path.commonpath([first_path, path])
                    if not root_dir or len(common) < len(root_dir):
                        root_dir = common
    
    with open(csv_path, "w", newline="", encoding=csv_encoding) as f:
        writer = csv.DictWriter(f, fieldnames=[
            "相対フォルダパス","ファイル名","サイズ(bytes)","検出エンコード","信頼度(%)","検出根拠","期待エンコード",
            "発見キーワード","エンコードチェック","キーワードチェック","最終判定"
        ])
        writer.writeheader()
        for r in rows:
            full_path = r.get("path", "")
            rel_path = get_relative_path(full_path, root_dir) if full_path else ""
            folder_path = os.path.dirname(rel_path) if rel_path else ""
            file_name = os.path.basename(full_path) if full_path else ""
            
            # 信頼度をパーセント表示
            confidence = r.get("confidence", "")
            if confidence and str(confidence).replace(".", "").isdigit():
                confidence = f"{float(confidence)*100:.1f}"
            
            converted_row = {
                "相対フォルダパス": folder_path,
                "ファイル名": file_name,
                "サイズ(bytes)": r.get("size_bytes", ""),
                "検出エンコード": get_display_encoding_name(r.get("encoding", "")),
                "信頼度(%)": confidence,
                "検出根拠": str(r.get("evidence", "")).replace('"', '""') if r.get("evidence") else "",
                "期待エンコード": get_display_encoding_name(r.get("expected_encoding", "")),
                "発見キーワード": str(r.get("keyword_found_codes", "")).replace('"', '""') if r.get("keyword_found_codes") else "",
                "エンコードチェック": "OK" if r.get("encoding_compliant", True) else "NG",
                "キーワードチェック": "OK" if r.get("keyword_compliant", True) else "NG",
                "最終判定": "OK" if (r.get("encoding_compliant", True) and r.get("keyword_compliant", True)) else "NG"
            }
            writer.writerow(converted_row)
    
    simple_csv_path = csv_path.replace('.csv', '_シンプル.csv')
    with open(simple_csv_path, "w", newline="", encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=[
            "相対フォルダパス","ファイル名","サイズ(bytes)","検出エンコード","期待エンコード",
            "キーワード発見","エンコードチェック","キーワードチェック","最終判定"
        ])
        writer.writeheader()
        for r in rows:
            full_path = r.get("path", "")
            rel_path = get_relative_path(full_path, root_dir) if full_path else ""
            folder_path = os.path.dirname(rel_path) if rel_path else ""
            file_name = os.path.basename(full_path) if full_path else ""
            
            keyword_count = ""
            if r.get("keyword_found_codes"):
                try:
                    found_codes = json.loads(str(r.get("keyword_found_codes", "{}")))
                    if isinstance(found_codes, dict):
                        total_count = sum(found_codes.values()) if found_codes else 0
                        keyword_count = f"{total_count}個" if total_count > 0 else "なし"
                    else:
                        keyword_count = "なし"
                except:
                    keyword_count = "なし"
            else:
                keyword_count = "なし"
            
            converted_row = {
                "相対フォルダパス": folder_path,
                "ファイル名": file_name,
                "サイズ(bytes)": r.get("size_bytes", ""),
                "検出エンコード": get_display_encoding_name(r.get("encoding", "")),
                "期待エンコード": get_display_encoding_name(r.get("expected_encoding", "")),
                "キーワード発見": keyword_count,
                "エンコードチェック": "OK" if r.get("encoding_compliant", True) else "NG",
                "キーワードチェック": "OK" if r.get("keyword_compliant", True) else "NG",
                "最終判定": "OK" if (r.get("encoding_compliant", True) and r.get("keyword_compliant", True)) else "NG"
            }
            writer.writerow(converted_row)

def fix_encoding_issues(cfg: Dict[str, Any], progress_callback=None):
    import shutil
    
    def normalize_encoding_for_python(encoding_name):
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
    
    def get_display_name(encoding_name):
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
    
    # ファイルリストを事前に取得してプログレス計算用
    file_list = list(iter_files(root, globs, recursive))
    total_files = len(file_list)
    
    results = []
    
    for i, file_path in enumerate(file_list):
        try:
            # プログレス更新
            if progress_callback:
                progress_callback(i, total_files, f"変換中... {os.path.basename(file_path)}")
                
            text, det = read_text_with_detect(file_path)
            current_encoding = det.get("encoding")
            
            encoding_check = check_encoding_compliance(file_path, folder_encoding_rules)
            expected_encoding = encoding_check.get("expected_encoding")
            
            rel_path = os.path.relpath(file_path, root)
            output_file_path = os.path.join(output_dir, rel_path)
            
            output_file_dir = os.path.dirname(output_file_path)
            os.makedirs(output_file_dir, exist_ok=True)
            
            if expected_encoding and not encoding_check.get("compliant", True):
                try:
                    python_current_encoding = normalize_encoding_for_python(current_encoding)
                    python_target_encoding = normalize_encoding_for_python(expected_encoding)
                    
                    # ファイルを読み込み
                    with open(file_path, 'r', encoding=python_current_encoding) as f:
                        content = f.read()
                    
                    # Shift_JISに変換する場合は、エンコードできない文字を処理
                    if python_target_encoding.lower() in ['shift_jis', 'cp932']:
                        try:
                            # まずエンコードテストを実行
                            test_encoded = content.encode(python_target_encoding)
                        except UnicodeEncodeError as encode_error:
                            # エンコードできない文字の詳細情報を取得
                            problem_char = content[encode_error.start:encode_error.end]
                            
                            # 一般的な文字置換マップ
                            char_replacements = {
                                '\xa0': ' ',    # ノーブレークスペース → 通常スペース
                                '\u2013': '-',  # エンダッシュ → ハイフン
                                '\u2014': '-',  # エムダッシュ → ハイフン
                                '\u2018': "'",  # 左シングルクォート → アポストロフィ
                                '\u2019': "'",  # 右シングルクォート → アポストロフィ
                                '\u201c': '"',  # 左ダブルクォート → ダブルクォート
                                '\u201d': '"',  # 右ダブルクォート → ダブルクォート
                                '\u2026': '...', # 省略記号 → ドット3つ
                            }
                            
                            # 文字置換を実行
                            for unicode_char, replacement in char_replacements.items():
                                content = content.replace(unicode_char, replacement)
                            
                            # 再度エンコードテスト
                            try:
                                content.encode(python_target_encoding)
                            except UnicodeEncodeError:
                                # それでもだめな場合は、エラー文字を '?' に置換
                                content = content.encode(python_target_encoding, errors='replace').decode(python_target_encoding)
                    
                    # ファイルを保存
                    with open(output_file_path, 'w', encoding=python_target_encoding) as f:
                        f.write(content)
                    
                    results.append({
                        "元ファイルパス": file_path,
                        "新ファイルパス": output_file_path,
                        "元エンコード": get_display_name(current_encoding),
                        "新エンコード": get_display_name(expected_encoding),
                        "変更結果": "変換成功",
                        "エラー内容": ""
                    })
                    
                except Exception as e:
                    shutil.copy2(file_path, output_file_path)
                    results.append({
                        "元ファイルパス": file_path,
                        "新ファイルパス": output_file_path,
                        "元エンコード": get_display_name(current_encoding),
                        "新エンコード": get_display_name(expected_encoding),
                        "変更結果": "変換失敗（コピー）",
                        "エラー内容": str(e)
                    })
            else:
                results.append({
                    "元ファイルパス": file_path,
                    "新ファイルパス": "スキップ（問題なし）",
                    "元エンコード": get_display_name(current_encoding),
                    "新エンコード": get_display_name(current_encoding),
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

def write_fix_csv(rows, csv_path: str, csv_encoding: str = "utf-8-sig"):
    def get_relative_path_for_fix(full_path, root_dir):
        """エンコード変換用の相対パス取得"""
        try:
            if root_dir and full_path.startswith(root_dir):
                rel_path = os.path.relpath(full_path, root_dir)
                return rel_path if rel_path != "." else ""
            return full_path
        except:
            return full_path
    
    # ルートディレクトリを推測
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
    
    converted_files = [r for r in rows if r.get("変更結果") == "変換成功"]
    failed_files = [r for r in rows if r.get("変更結果") == "変換失敗（コピー）"]
    skipped_files = [r for r in rows if r.get("変更結果") == "変換不要（スキップ）"]
    error_files = [r for r in rows if r.get("変更結果") == "処理失敗"]
    
    with open(csv_path, "w", newline="", encoding=csv_encoding) as f:
        writer = csv.DictWriter(f, fieldnames=[
            "カテゴリ","元ファイル相対パス","新ファイル相対パス","元エンコード","新エンコード","処理結果","エラー詳細"
        ])
        # writer.writeheader()  # 表头行を削除
        
        # 総括情報（各項目を1行ずつ表示）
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
            "元ファイル相対パス": f"処理日時: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "新ファイル相対パス": "",
            "元エンコード": "",
            "新エンコード": "",
            "処理結果": "",
            "エラー詳細": ""
        })
        
        # 空行
        writer.writerow({})
        
        # 詳細情報のタイトル行
        writer.writerow({
            "カテゴリ": "📋 詳細処理結果",
            "元ファイル相対パス": "元ファイルの相対パス",
            "新ファイル相対パス": "新ファイルの相対パス", 
            "元エンコード": "変換前エンコード",
            "新エンコード": "変換後エンコード",
            "処理結果": "処理ステータス",
            "エラー詳細": "エラー内容・備考"
        })
        
        # 全ての処理結果を統一して表示
        all_files = converted_files + failed_files + skipped_files + error_files
        
        for r in all_files:
            orig_rel = get_relative_path_for_fix(r.get("元ファイルパス", ""), root_dir)
            new_rel = get_relative_path_for_fix(r.get("新ファイルパス", ""), root_dir)
            
            # 結果に応じたアイコンを設定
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

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    cfg_path = os.path.join(script_dir, "config.json")
    if not os.path.isfile(cfg_path):
        print(f"ERROR: config.json not found in {script_dir}")
        sys.exit(1)

    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    rows = scan_with_config(cfg)
    csv_path = cfg.get("csv_path", "スキャン結果.csv")
    csv_encoding = cfg.get("csv_encoding", "cp932-sig")
    write_csv(rows, csv_path, csv_encoding)
    print(f"Done. {len(rows)} files scanned -> {csv_path}")

if __name__ == "__main__":
    main()
