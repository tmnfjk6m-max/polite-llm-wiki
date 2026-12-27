#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""有禮貌LLM Wiki — 來源檢核工具。

用法：
  python3 tools/verify_sources.py --offline        # 離線檢查欄位、編號、重複、摘要（預設）
  python3 tools/verify_sources.py --online         # 抽查前 50 條 URL/DOI
  python3 tools/verify_sources.py --online --limit 200
  python3 tools/verify_sources.py --online --all   # 全量驗 URL/DOI（慢）
  python3 tools/verify_sources.py --online --out 來源庫/檢核日誌_追加.jsonl

環境：Python 3.9+，僅用標準庫。來源檔：來源庫/sources.json。
"""
import argparse
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "來源庫", "sources.json")
AXIS_TARGET = {"C": 160, "J": 110, "W": 130, "E": 110, "X": 50}
ENTRY_RANGE = {f"{i:02d}" for i in range(1, 15)}
UA = "polite-llm-wiki-verifier/0.1 (bibliographic verification)"


def fail(msg):
    print("[FAIL] " + msg)
    return False


def load_sources():
    with open(SRC, encoding="utf-8") as f:
        return json.load(f)


def check_offline(sources):
    ok = True
    if not (560 <= len(sources) <= 1000):
        ok = fail(f"來源總數 {len(sources)}，不在 560–1000")
    ids = [r.get("id", "") for r in sources]
    exp = [f"S{i:03d}" for i in range(1, len(sources) + 1)]
    if ids != exp:
        ok = fail("S 編號不連續或順序錯誤")
    ax = Counter(r.get("axis") for r in sources)
    for k, v in AXIS_TARGET.items():
        if ax.get(k, 0) < v:
            ok = fail(f"軸 {k} 條數 {ax.get(k)}，低於下限 {v}")
    sub = Counter(r.get("subaxis") for r in sources)
    print("[INFO] 子軸：" + "；".join(f"{k} {v}" for k, v in sorted(sub.items())))
    print("[INFO] 類型：" + "；".join(f"{k} {v}" for k, v in Counter(r.get("type_final") for r in sources).most_common()))
    print("[INFO] 通道：" + "；".join(f"{k} {v}" for k, v in Counter(r.get("channel") for r in sources).most_common()))

    fields = ["id", "axis", "subaxis", "type_final", "channel", "title", "author", "year",
              "url", "status", "checkdate", "summary", "cited"]
    bad_fields, bad_status, bad_len, bad_cited, bad_iso = [], [], [], [], []
    dois, urls, titles = Counter(), Counter(), Counter()
    for r in sources:
        rid = r.get("id", "?")
        for f in fields:
            if not str(r.get(f, "")).strip():
                bad_fields.append((rid, f))
        if r.get("status") != "已核":
            bad_status.append((rid, r.get("status")))
        s = r.get("summary", "")
        if len(s) > 100:
            bad_len.append((rid, len(s)))
        if not isinstance(r.get("cited"), list) or not r.get("cited"):
            bad_cited.append(rid)
        else:
            for e in r["cited"]:
                if e not in ENTRY_RANGE:
                    bad_cited.append((rid, e))
        if r.get("iso") and not re.fullmatch(r"\d{4}(-\d{2}-\d{2})?", str(r["iso"])):
            bad_iso.append((rid, r.get("iso")))
        if r.get("doi"):
            dois[r["doi"].lower()] += 1
        if r.get("url"):
            urls[r["url"].strip()] += 1
        if r.get("title"):
            titles[re.sub(r"\s+", " ", r["title"].strip().lower())] += 1

    if bad_fields:
        ok = fail(f"缺欄位 {len(bad_fields)} 處：{bad_fields[:6]}")
    if bad_status:
        ok = fail(f"狀態非已核 {len(bad_status)} 條：{bad_status[:6]}")
    if bad_len:
        ok = fail(f"摘要超過 100 字 {len(bad_len)} 條：{bad_len[:6]}")
    if bad_cited:
        ok = fail(f"引用詞條欄位異常 {len(bad_cited)} 處：{bad_cited[:6]}")
    if bad_iso:
        ok = fail(f"iso 格式異常：{bad_iso[:6]}")
    dupd = [k for k, v in dois.items() if v > 1]
    dupu = [k for k, v in urls.items() if v > 1]
    dupt = [k for k, v in titles.items() if v > 1]
    if dupd:
        ok = fail(f"重複 DOI {len(dupd)} 組：{dupd[:5]}")
    if dupu:
        ok = fail(f"重複 URL {len(dupu)} 組：{dupu[:5]}")
    if dupt:
        ok = fail(f"重複標題 {len(dupt)} 組：{dupt[:5]}")
    if ok:
        print(f"[OK] 離線檢查通過：{len(sources)} 條、已核 {sum(1 for r in sources if r['status']=='已核')}、未核 0、重複 0、摘要皆 ≤100 字")
    return ok


def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.geturl()
    except urllib.error.HTTPError as e:
        return e.code, url
    except Exception as e:
        return 0, str(e)[:120]


def check_online(sources, limit, all_flag, out_path, timeout):
    targets = sources if all_flag else sources[:limit]
    ok_n = 0
    logs = []
    for i, r in enumerate(targets, 1):
        if r.get("doi"):
            target = "https://api.crossref.org/works/" + urllib.parse.quote(r["doi"], safe="/()[]:;")
            kind = "doi"
        else:
            target = r.get("url", "")
            kind = "url"
        status, final = fetch(target, timeout=timeout)
        good = 200 <= status < 400
        if good:
            ok_n += 1
        else:
            print(f"[WARN] {r.get('id')} {kind} HTTP {status} {target[:90]}")
        logs.append({
            "ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "id": r.get("id"), "kind": kind, "target": r.get("doi") or r.get("url"),
            "method": "crossref_api_get" if kind == "doi" else "http_get",
            "http_status": status, "final_url": final if isinstance(final, str) else "",
            "note": "verify_sources.py --online",
        })
        time.sleep(0.15)
        if i % 20 == 0:
            print(f"[INFO] 已驗 {i}/{len(targets)}，成功 {ok_n}")
    if out_path:
        with open(out_path, "a", encoding="utf-8") as f:
            for row in logs:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"[INFO] 已寫出 {len(logs)} 筆至 {out_path}")
    print(f"[{'OK' if ok_n == len(targets) else 'WARN'}] 線上檢查：{ok_n}/{len(targets)} 成功（0 視為連線失敗，非來源不存在）")
    return ok_n == len(targets)


def main():
    ap = argparse.ArgumentParser(description="有禮貌LLM Wiki 來源檢核")
    ap.add_argument("--offline", action="store_true", help="離線檢查（預設）")
    ap.add_argument("--online", action="store_true", help="線上檢查 URL/DOI")
    ap.add_argument("--limit", type=int, default=50, help="線上抽查筆數（預設 50）")
    ap.add_argument("--all", action="store_true", help="線上一次全驗（慢）")
    ap.add_argument("--out", default="", help="追加寫出 JSONL 檢核日誌")
    ap.add_argument("--timeout", type=int, default=25, help="單筆逾時秒數")
    args = ap.parse_args()
    if not os.path.exists(SRC):
        print(f"[FAIL] 找不到 {SRC}")
        return 2
    sources = load_sources()
    ok = check_offline(sources)
    if args.online:
        import urllib.parse
        ok = check_online(sources, args.limit, args.all, args.out, args.timeout) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())