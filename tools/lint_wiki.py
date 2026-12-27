#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""有禮貌LLM Wiki — 結構、引用、連結與公開清潔檢查。

執行：python3 tools/lint_wiki.py
全部通過回傳 0；有錯誤回傳 1。
"""
import json
import os
import re
import sys
import urllib.parse
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIKI = os.path.join(ROOT, "有禮貌LLM Wiki")
SRC_DIR = os.path.join(ROOT, "來源庫")
SOURCES = os.path.join(SRC_DIR, "sources.json")

errors = []
warnings = []


def err(msg):
    errors.append(msg)
    print("[FAIL] " + msg)


def warn(msg):
    warnings.append(msg)
    print("[WARN] " + msg)


def parse_frontmatter(text):
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end < 0:
        return None
    fm = {}
    for line in text[4:end].splitlines():
        if ":" in line and not line.startswith((" ", "\t", "-")):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm


def strip_code(text):
    text = re.sub(r"```[\s\S]*?```", "", text)
    text = re.sub(r"`[^`\n]*`", "", text)
    return text


def check_required():
    req = [
        "README.md", "LICENSE", ".gitignore", "AGENT.md", "更新日誌.md", "有禮貌LLM Wiki.md",
        "有禮貌LLM Wiki/00-首頁.md", "來源庫/來源總表.md", "來源庫/統計報表.md",
        "來源庫/檢核日誌_2026-12-27.jsonl", "來源庫/sources.json",
        "skills/有禮貌/SKILL.md", "tools/verify_sources.py", "tools/lint_wiki.py",
        "tools/mirror_push.sh", "tools/harvest_crossref.py",
    ]
    for p in req:
        if not os.path.exists(os.path.join(ROOT, p)):
            err("缺少必要檔案：" + p)
    lic = open(os.path.join(ROOT, "LICENSE"), encoding="utf-8").read() if os.path.exists(os.path.join(ROOT, "LICENSE")) else ""
    if "MIT License" not in lic:
        err("LICENSE 非 MIT")


def check_sources():
    if not os.path.exists(SOURCES):
        return []
    data = json.load(open(SOURCES, encoding="utf-8"))
    if not (560 <= len(data) <= 1000):
        err(f"sources.json 條數 {len(data)} 不在 560–1000")
    ids = [r.get("id") for r in data]
    if ids != [f"S{i:03d}" for i in range(1, len(data) + 1)]:
        err("sources.json S 編號不連續")
    ax = Counter(r.get("axis") for r in data)
    for k, v in {"C": 160, "J": 110, "W": 130, "E": 110, "X": 50}.items():
        if ax.get(k, 0) < v:
            err(f"軸 {k} 條數 {ax.get(k)} < 下限 {v}")
    for key, label in (("doi", "DOI"), ("url", "URL")):
        cnt = Counter(str(r.get(key, "")).strip().lower() for r in data if r.get(key))
        dups = [k for k, v in cnt.items() if v > 1]
        if dups:
            err(f"重複 {label} {len(dups)} 組：{dups[:5]}")
    for r in data:
        if r.get("status") != "已核":
            err(f"{r.get('id')} 狀態非已核")
        if len(r.get("summary", "")) > 100:
            err(f"{r.get('id')} 摘要超過 100 字")
        for f in ("id", "axis", "subaxis", "type_final", "channel", "title", "author", "year", "url", "status", "checkdate", "summary", "cited"):
            if not str(r.get(f, "")).strip():
                err(f"{r.get('id')} 缺欄位 {f}")
    # source table rows
    st_path = os.path.join(SRC_DIR, "來源總表.md")
    if os.path.exists(st_path):
        st = open(st_path, encoding="utf-8").read()
        rows = re.findall(r"^\| (S\d{3}) \|", st, re.M)
        if len(rows) != len(data):
            err(f"來源總表列數 {len(rows)} != sources.json {len(data)}")
        if rows != ids:
            err("來源總表 S 編號與 sources.json 不一致或順序錯")
    # log jsonl
    log_path = os.path.join(SRC_DIR, "檢核日誌_2026-12-27.jsonl")
    if os.path.exists(log_path):
        lines = [l for l in open(log_path, encoding="utf-8") if l.strip()]
        if len(lines) < len(data):
            err(f"檢核日誌行數 {len(lines)} < sources.json {len(data)}")
        else:
            try:
                for i, l in enumerate(lines, 1):
                    j = json.loads(l)
                    if not all(k in j for k in ("ts", "id", "kind", "target", "method", "http_status", "final_url", "note")):
                        err(f"檢核日誌第 {i} 行欄位不全")
            except Exception as e:
                err("檢核日誌 JSONL 解析失敗：" + str(e))
    print(f"[INFO] 來源：{len(data)} 條；軸 {dict(ax)}")
    return data


def check_entries():
    edir = os.path.join(WIKI, "詞條")
    files = sorted(f for f in os.listdir(edir) if f.endswith(".md")) if os.path.isdir(edir) else []
    if len(files) != 15:
        err(f"詞條數 {len(files)} != 15")
    for fn in files:
        p = os.path.join(edir, fn)
        txt = open(p, encoding="utf-8").read()
        fm = parse_frontmatter(txt)
        if fm is None:
            err(f"{fn} 缺 frontmatter")
        else:
            for k in ("title", "tags", "created", "updated", "source"):
                if k not in fm:
                    err(f"{fn} frontmatter 缺 {k}")
        if "（來源：見來源總表" in txt:
            err(f"{fn} 仍有未替換的「來源：見來源總表」")
        num = fn[:2]
        if num == "00":
            continue
        m = re.search(r"## 引用來源（共 (\d+) 條）", txt)
        if not m:
            err(f"{fn} 缺引用來源章節")
            continue
        cnt = int(m.group(1))
        need = 20 if num == "01" else 15 if num in ("02", "03", "04", "05") else 5
        if cnt < need:
            err(f"{fn} 引用 {cnt} 條 < 下限 {need}")
        links = re.findall(r"^- (S\d{3}) \[", txt, re.M)
        if len(links) < 5:
            err(f"{fn} 列示代表來源少於 5 條")
    # checklists/templates frontmatter
    for sub in ("檢查表", "模板"):
        d = os.path.join(WIKI, sub)
        for fn in sorted(os.listdir(d)):
            if fn.endswith(".md"):
                txt = open(os.path.join(d, fn), encoding="utf-8").read()
                if parse_frontmatter(txt) is None:
                    err(f"{sub}/{fn} 缺 frontmatter")
    print(f"[INFO] 詞條 {len(files)} 篇；檢查表 3 份；模板 2 份")


def iter_markdown():
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", ".obsidian", "__pycache__", "reports")]
        for f in files:
            if f.endswith(".md"):
                yield os.path.join(root, f)


def check_links():
    broken = []
    for p in iter_markdown():
        txt = strip_code(open(p, encoding="utf-8").read())
        for m in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", txt):
            target = m.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = target.split("#")[0]
            if not target:
                continue
            target = urllib.parse.unquote(target)
            full = os.path.normpath(os.path.join(os.path.dirname(p), target))
            if not full.startswith(ROOT):
                broken.append((os.path.relpath(p, ROOT), target, "越出倉庫"))
                continue
            if not os.path.exists(full):
                broken.append((os.path.relpath(p, ROOT), target, "不存在"))
    if broken:
        err(f"內部連結斷鏈 {len(broken)} 條：{broken[:8]}")
    else:
        print("[INFO] 內部連結：0 斷鏈")


def check_public_clean():
    forbidden = ["/home/user", "/Users/", "~/Doubao", "shayu-ledger", "gitee_token", "ghp_", "state.json", "cnhaowei", "mailto:", "BEGIN PRIVATE KEY"]
    hits = []
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", ".obsidian", "__pycache__", "reports")]
        for f in files:
            if not f.endswith((".md", ".py", ".sh", ".json", ".jsonl", ".txt")):
                continue
            p = os.path.join(root, f)
            if os.path.relpath(p, ROOT) == os.path.join("tools", "lint_wiki.py"):
                continue
            try:
                txt = open(p, encoding="utf-8").read()
            except Exception:
                continue
            for s in forbidden:
                if s in txt:
                    hits.append((os.path.relpath(p, ROOT), s))
    if hits:
        err(f"公開清潔掃描命中 {len(hits)} 處：{hits[:8]}")
    else:
        print("[INFO] 公開清潔：0 私路徑、0 憑證、0 個資")


def check_skill():
    p = os.path.join(ROOT, "skills", "有禮貌", "SKILL.md")
    if not os.path.exists(p):
        return
    txt = open(p, encoding="utf-8").read()
    fm = parse_frontmatter(txt)
    if not fm:
        err("SKILL.md 缺 frontmatter")
    else:
        if fm.get("name") != "有禮貌":
            err("SKILL.md frontmatter name 非 有禮貌")
        if not fm.get("location"):
            err("SKILL.md frontmatter 缺 location")
    for kw in ("G0", "G1", "G2", "G3", "G4", "G5", "須皇上親閱", "無紀錄不出", "豁免"):
        if kw not in txt:
            err(f"SKILL.md 缺關鍵字 {kw}")
    print("[INFO] Skill：名稱、location、G0–G5、六步與硬規則齊備")


def main():
    check_required()
    check_sources()
    check_entries()
    check_links()
    check_public_clean()
    check_skill()
    print(f"[{'OK' if not errors else 'FAIL'}] lint_wiki：錯誤 {len(errors)}、警告 {len(warnings)}")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())