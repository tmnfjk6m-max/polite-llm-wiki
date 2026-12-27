---
title: 有禮貌 LLM Wiki
version: 0.3.0
updated: 2026-12-27
license: MIT
---

# 有禮貌 LLM Wiki

> 給 AI 與人的禮貌參考庫：把中華、日本、英語世界、歐陸與跨文化理論中關於「有禮貌」與「正式書信」的文獻，整理成可查、可引、可檢核的 Obsidian Wiki，並附上一道「對外發文必過」的禮貌技能。

- GitHub：<https://github.com/tmnfjk6m-max/polite-llm-wiki>
- Gitee：<https://gitee.com/tmnfjk6m/polite-llm-wiki>
- Release v0.3.0：<https://github.com/tmnfjk6m-max/polite-llm-wiki/releases/tag/v0.3.0>
- 舊版 v0.2.1：<https://github.com/tmnfjk6m-max/polite-llm-wiki/releases/tag/v0.2.1>
- 舊版 v0.2.0：<https://github.com/tmnfjk6m-max/polite-llm-wiki/releases/tag/v0.2.0>
- 舊版 v0.1.0：<https://github.com/tmnfjk6m-max/polite-llm-wiki/releases/tag/v0.1.0>

## 這個 Wiki 有什麼

| 內容 | 數量 | 位置 |
|---|---:|---|
| 核心詞條 | 15 篇 | `有禮貌LLM Wiki/詞條/` |
| 場合速查與檢核表 | 3 份 | `有禮貌LLM Wiki/檢查表/` |
| 來源／紀錄模板 | 2 份 | `有禮貌LLM Wiki/模板/` |
| 已核來源 | **560 條** | `來源庫/來源總表.md` |
| 檢核日誌 | 560 筆 | `來源庫/檢核日誌_2026-12-27.jsonl` |
| 對外發文門禁 Skill | 1 套 | `skills/有禮貌/SKILL.md` |

### 來源分布

| 文化軸 | 條數 | 代表內容 |
|---|---:|---|
| C 中華 | 160 | ctext 45 部古典原典、台灣與香港官方／校院應用文文件、現代漢語禮貌與商務書信研究 |
| J 日本 | 110 | 敬語体系、ビジネスメール、書簡文例、日本禮貌語用研究 |
| W 英語西方 | 130 | 禮貌理論（Brown & Levinson、Leech 等）、經典禮儀書、商務電郵、社群與機構規範 |
| E 歐陸 | 110 | 法國 politesse、德國 Höflichkeit、西班牙 cortesía、義大利 galateo、其他歐洲語文與跨歐比較 |
| X 跨文化理論 | 50 | 跨文化語用、面子理論、國際禮賓與外交禮儀 |

每條來源均含：編號、文化軸、子軸、類型、主通道、語言、標題、作者／機構、年、媒介、URL、DOI、ISBN、狀態、檢核日、摘要、引用詞條、備註。摘要限 100 字內；狀態「已核」方可引用。

## 從哪裡開始讀

1. 先看 `有禮貌LLM Wiki/00-首頁.md`。
2. 想知道「人類對有禮貌的定義」：讀 `詞條/01-禮貌定義與跨文化統整.md`。
3. 要回一封信或發一則訊息：先讀 `檢查表/場合速查.md`，再讀 1–2 篇對應詞條（02–14）。
4. 真正要對外發出：走 `skills/有禮貌/SKILL.md` 的 G0–G5 六步，並填寫 `模板/禮貌檢核紀錄模板.md`。

## 有禮貌 Skill（對外發文門禁）

Skill 正本在 `skills/有禮貌/SKILL.md`。核心規則：

- **G0 判對外否** → **G1 七元**（渠道、對象、關係、文化軸、目的、語氣、是否 AI 代筆）→ **G2 讀場合速查＋詞條** → **G3 過檢核表**（義 Y1–Y6／禮 L1–L12／合 H1–H10）→ **G4 判定**（全 ✔ 通過；✘ 改寫至多 2 輪）→ **G5 寫紀錄**。
- **無紀錄不出**：未附檢核紀錄或免檢短式，視為未過門禁。
- **高風險必親閱**：金額／報價、期限／交期、責任承諾、道歉、投訴、法務、對具體人名之指控、情感慰問，一律標「須皇上親閱」，不得自發。
- **不造假、不越權、不硬套古語**：跨文化取折中；中國人禮節須辨地域與新舊派；來源未核如實記明。
- 豁免四類：內部筆記、程式碼與指令、測試字串、皇上當面明示免檢（僅該次）。

Skill 安裝時，`SKILL.md` frontmatter 需含 `name: 有禮貌` 與 `location: 有禮貌`。實際使用時先讀 `檢查表/場合速查.md`，只讀相關詞條 1–2 篇以節省上下文。

### 檢核紀錄放哪裡

- 一律寫本機 `reports/politeness/YYYY-MM-DD_HHmm_<渠道>_<序>.md`，**不入公開倉**。
- 紀錄含：日期、渠道、對象關係、文化軸、目的、七元表、所讀詞條、檢核結果、改寫輪次、最終稿、判定。
- 涉及第三方個資時去識別；憑證、密碼、token、Cookie 一律不得寫入。

## 倉庫結構

```text
polite-llm-wiki/
├── README.md
├── LICENSE
├── AGENT.md
├── .gitignore
├── 更新日誌.md
├── 有禮貌LLM Wiki.md              ← Obsidian 根入口
├── 有禮貌LLM Wiki/
│   ├── 00-首頁.md
│   ├── 詞條/                       ← 00–14 共 15 篇
│   ├── 檢查表/                     ← 場合速查、對外發文檢核表、改寫與退回規則
│   └── 模板/                       ← 來源條目模板、禮貌檢核紀錄模板
├── 來源庫/
│   ├── 來源總表.md                 ← S001–S560 正本
│   ├── 軸_中華.md 軸_日本.md 軸_英語西方.md 軸_歐陸.md 軸_跨文化理論.md
│   ├── 統計報表.md
│   ├── 檢核日誌_2026-12-27.jsonl
│   └── sources.json
├── skills/
│   └── 有禮貌/SKILL.md
└── tools/
    ├── verify_sources.py
    ├── lint_wiki.py
    ├── mirror_push.sh
    └── harvest_crossref.py
```

## 在 Obsidian 使用

1. 下載或 clone 本倉。
2. 把整個 `polite-llm-wiki/` 當作 vault 開啟（或把 `有禮貌LLM Wiki/` 與 `來源庫/` 複製到既有 vault）。
3. 入口：`有禮貌LLM Wiki.md`；首頁：`有禮貌LLM Wiki/00-首頁.md`。
4. 建議關閉「自動轉換內部連結」之外的干擾外掛；本 Wiki 用相對 Markdown 連結，不用外掛亦可讀。
5. 三機（MacBook Air、MacBook Pro、Mac mini）的 Obsidian 已於 2026-12-27 同步至本倉版本；VM 亦已安裝 `有禮貌` Skill。

## 維護與檢核

```bash
python3 tools/verify_sources.py --offline   # 離線核對 560 條欄位、編號、重複與摘要長度
python3 tools/verify_sources.py --online    # 重新驗 URL/DOI（較慢，需網路）
python3 tools/lint_wiki.py                  # 結構、引用數、內部連結、公開清潔檢查
bash tools/mirror_push.sh                   # 推送 GitHub 與 Gitee（遠端需先設定）
```

維護規則：

- 新來源先寫 `來源條目模板.md`，再登錄 `來源庫/sources.json` 與 `來源總表.md`；一次定 S 號，不改號。
- 未核來源不得標「已核」，不得造 URL、DOI、ISBN；查無如實記缺口。
- 每篇詞條至少 5 條來源（01 ≥ 20、02–05 各 ≥ 15），詞條末尾「引用來源」由來源表對應生成。
- 變更後更新 `更新日誌.md`、`統計報表.md`，並跑 `lint_wiki.py` 至 exit 0。
- 雙倉推送：GitHub 與 Gitee 均已開通；以 `tools/mirror_push.sh` 推送同一 tag。

## 版本

目前版本 **v0.3.0**（2026-12-27）：完成 V4 抽樣覆核與 V7 斷言標籤，V3 配額缺口仍如實列帳。詳細變更見 `更新日誌.md`。

## 授權

MIT License，見 `LICENSE`。轉載或再利用來源文獻時，請同時遵守各來源原站授權與引用規範。

## 已知限制

- 560 條來源中，部分 Crossref 條目為學術論文書目；摘要由原題與刊物資訊自動化整理，未逐篇精讀全文；需要引用具體論點時，請回到原文核對。
- 日本古典「書簡／往来物」在 Crossref 索引覆蓋有限，本版以敬語指南與商務書信研究補足；後續版本可再擴充青空文庫、國會圖書館等古典書簡原典。
- 類型與通道配額屬規劃參考，實際分布以文獻客觀內容分類，詳見 `來源庫/統計報表.md`。
- 三機 Obsidian 同步已於 2026-12-27 完成；未來每次對外發文自動留痕，仍需在皇上本機環境逐步落地。