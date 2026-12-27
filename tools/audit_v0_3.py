#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""有禮貌LLM Wiki — v0.3.0 驗收稽核：V3 配額、V4 抽樣、V7 斷言標籤。

用法：
  python3 tools/audit_v0_3.py                 # 離線：V3 + V7
  python3 tools/audit_v0_3.py --online        # 另跑 V4 隨機 56 條狀態覆核
  python3 tools/audit_v0_3.py --online --seed 20261227 --out 來源庫/V4抽樣覆核_2026-12-27.json
"""
import argparse, glob, json, os, random, re, sys, time, urllib.error, urllib.parse, urllib.request
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "來源庫", "sources.json")
AXIS_MIN = {"C": 160, "J": 110, "W": 130, "E": 110, "X": 50}
SUB_MIN = {
    "古典原典": 45, "現代大陸": 55, "台灣": 35, "港澳與海外": 15, "中外對照": 10,
    "古典書簡": 20, "敬語指南": 30, "商務禮儀": 35, "書信文例": 25,
    "經典禮儀": 30, "禮貌理論": 30, "商務書信與電郵": 35, "社群與機構規範": 20, "其他英語圈": 15,
    "法國": 25, "德國": 25, "西班牙": 15, "義大利": 15, "其他歐洲": 20, "跨歐比較": 10,
    "跨文化溝通": 15, "國際禮賓": 15,
}
TYPE_MIN = {"原典與權威指南": 110, "學術論文與專著": 140, "機構與官方規範": 80, "實務指南與文章": 190, "辭書與語料": 40}
CH_MIN = {"正式書信": 120, "商務電郵": 100, "即時通訊": 100, "社交平台": 80, "當面與致辭": 110, "敏感場合": 50}
CHANNELS = tuple(CH_MIN)
TAG_RE = re.compile(r"〔S\d{3}｜(C|J|W|E|X)｜(正式書信|商務電郵|即時通訊|社交平台|當面與致辭|敏感場合)｜[^｜〕]+｜[^〕]+〕")


def load():
    return json.load(open(SRC, encoding="utf-8"))


def audit_v3(S):
    rows = []
    ax, sub, ty, ch, cell = Counter(), Counter(), Counter(), Counter(), Counter()
    for r in S:
        ax[r["axis"]] += 1; sub[r["subaxis"]] += 1; ty[r["type_final"]] += 1; ch[r["channel"]] += 1
        if r["axis"] in "CJWE": cell[(r["axis"], r["channel"])] += 1
    def line(label, current, target):
        gap = max(0, target - current)
        rows.append((label, current, target, gap, "達" if gap == 0 else f"缺 {gap}"))
    for k, v in AXIS_MIN.items(): line(f"軸 {k}", ax[k], v)
    for k, v in SUB_MIN.items(): line(f"子軸 {k}", sub[k], v)
    for k, v in TYPE_MIN.items(): line(f"類型 {k}", ty[k], v)
    for k, v in CH_MIN.items(): line(f"通道 {k}", ch[k], v)
    for a in "CJWE":
        for c in CHANNELS: line(f"軸×通道 {a}×{c}", cell[(a, c)], 10)
        line(f"正式書信 {a}", cell[(a, "正式書信")], 25)
    print("[V3] 配額核算（未達項）")
    miss = [x for x in rows if x[3] > 0]
    for x in miss: print(f"  - {x[0]}：{x[1]}／{x[2]}（{x[4]}）")
    print(f"[V3] 達標 {len(rows)-len(miss)}／{len(rows)} 項；未達 {len(miss)} 項；N={len(S)}")
    return {"total": len(S), "items": len(rows), "missed": len(miss), "gaps": miss}


def audit_v7():
    entries = sorted(glob.glob(os.path.join(ROOT, "有禮貌LLM Wiki", "詞條", "*.md")))
    asserts = []
    for f in entries:
        n = int(os.path.basename(f)[:2])
        if n < 2 or n > 12: continue
        for ln, l in enumerate(open(f, encoding="utf-8"), 1):
            if l.strip() and re.search(r"宜|忌|勿|不得|必", l) and not l.startswith(("#", "|", ">", "- S", "---")):
                asserts.append({"file": os.path.basename(f), "line": ln, "text": l.strip()})
    rng = random.Random(20261227)
    sample = rng.sample(asserts, min(30, len(asserts)))
    ok = sum(1 for a in sample if TAG_RE.search(a["text"]))
    print(f"[V7] 斷言句 {len(asserts)} 條；隨機抽 {len(sample)} 條；附 S 號＋四域標籤 {ok}／{len(sample)}")
    return {"assertions": len(asserts), "sample": len(sample), "tagged": ok,
            "rate": round(ok / len(sample) * 100, 1) if sample else 0}


def audit_v4(S, seed, out):
    rng = random.Random(seed)
    sample = rng.sample(S, 56)
    rec = []
    for i, r in enumerate(sample, 1):
        if r.get("doi"):
            u = "https://doi.org/api/handles/" + urllib.parse.quote(r["doi"], safe="/()[]:;.")
        else:
            u = r["url"]
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "polite-llm-wiki-verifier/0.3"})
            code = urllib.request.urlopen(req, timeout=25).status
        except urllib.error.HTTPError as e:
            code = e.code
        except Exception:
            code = 0
        good = 200 <= code < 400
        rec.append({"id": r["id"], "kind": "doi" if r.get("doi") else "url", "target": r.get("doi") or r.get("url"),
                    "http_status": code, "recorded_status": r.get("status"), "match": good and r.get("status") == "已核"})
        time.sleep(0.15)
    ok = sum(1 for x in rec if x["match"])
    print(f"[V4] 隨機抽 56 條；狀態相符 {ok}／56（{ok/56*100:.1f}%）")
    if out:
        json.dump({"date": "2026-12-27", "seed": seed, "sample": len(rec), "match": ok, "rows": rec},
                  open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f"[V4] 明細已寫 {out}")
    return {"sample": len(rec), "match": ok, "rate": round(ok / len(rec) * 100, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--online", action="store_true")
    ap.add_argument("--seed", type=int, default=20261227)
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    S = load()
    v7 = audit_v7()
    v3 = audit_v3(S)
    v4 = audit_v4(S, args.seed, args.out) if args.online else None
    return 0 if v7["rate"] == 100 and (not v4 or v4["rate"] >= 95) else 1


if __name__ == "__main__":
    sys.exit(main())
