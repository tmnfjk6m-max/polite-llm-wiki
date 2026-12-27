#!/usr/bin/env bash
# 有禮貌LLM Wiki — 雙倉推送腳本
# 前提：已在本機設定好 github 與 gitee 兩個 git remote（憑證不入倉）。
# 用法：bash tools/mirror_push.sh [branch]
set -euo pipefail
cd "$(dirname "$0")/.."
BRANCH="${1:-main}"

for r in github gitee; do
  if ! git remote get-url "$r" >/dev/null 2>&1; then
    echo "[FAIL] 缺少 git remote：$r" >&2
    exit 1
  fi
done

echo "[1/4] 離線來源檢核"
python3 tools/verify_sources.py --offline

echo "[2/4] Wiki 結構與公開清潔檢查"
python3 tools/lint_wiki.py

echo "[3/4] 推送分支 $BRANCH 至 GitHub 與 Gitee"
git push github "$BRANCH"
git push gitee "$BRANCH"

echo "[4/4] 推送標籤（若有）"
git push github --tags
git push gitee --tags

echo "[OK] 雙倉推送完成；請再核對兩倉 HEAD 是否一致。"