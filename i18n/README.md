# i18n 維護說明

成品 HTML 維持單檔、離線可用；翻譯在這裡維護，發布前注入 HTML。
一般使用者不需要任何操作，直接開 HTML 即可；本說明給維護者與翻譯貢獻者。

## 檔案

- `<tool>.zh.json`：繁體中文對照清單（key = 原文），**不注入**，是其他語言的對照基準。
- `<tool>.en.json` / `<tool>.ja.json`：譯文，key 與 zh 完全一致、順序相同，發布前注入。
- 工具名稱：`ec10e`、`index`、`trackball`（指令省略時預設 `ec10e`）。
- HTML 字典區間以 `I18N:BEGIN/END` 標記，**不要直接改該區間**。

## 操作方法：修改譯文

1. 改 JSON：編輯 `i18n/<tool>.<lang>.json` 的譯文（不要改 key、不要改順序，
   `{a}`、`{b}` 等 placeholder 必須保留）。
2. 注入：`python3 tools/inject-i18n.py inject <tool>`
3. 開 HTML 確認：直接用瀏覽器開該工具 HTML（本地檔案即可，不需 server），
   切換到修改的語言目視確認版面與文字。
4. 驗證：`python3 tools/inject-i18n.py --check <tool>`
   （parity / placeholder / 重複 key / drift 檢查，只驗證不寫入；
   失敗時 exit 非零且不寫入任何檔案）。
5. Commit：JSON 與注入後的 HTML **一起** commit，兩者必須同步。

三個工具都改了就逐一跑，或分別對 `ec10e`、`index`、`trackball` 執行。

## 操作方法：新增字串

1. 先在 HTML 程式碼與畫面文字中加入繁中原文（中文原文即字典 key）。
2. 在 `i18n/<tool>.zh.json` 加入該 key（值 = 原文本身），
   並在每個語言檔加入對應譯文，位置與順序三檔一致。
3. 跑 `inject` → 開 HTML 三語確認 → `--check` → 一起 commit。

漏加任一語言檔時，`--check` 的 parity 檢查會報錯，不會靜默通過。

## 操作方法：新增語言

1. 複製 `i18n/<tool>.zh.json` 為 `i18n/<tool>.<新語言>.json`，逐條改譯文
   （key 不動、placeholder 保留）。
2. 在 `tools/inject-i18n.py` 的 `TOOLS` 登記新語言（語言順序決定注入陣列位置，
   新語言加在最後，不要調整既有順序）。
3. 在該工具 HTML 補：語言切換按鈕、瀏覽器語言偵測、`t()` 索引、
   必要時 `html[lang=...]` 版面防溢出 CSS。
4. 跑 `inject` → 開 HTML 確認新語言完整顯示、無殘留中文 → `--check` → commit。
5. README 若有該語言版本，補上 `?lang=` 連結。

## 救援：成品字典被直接改了

若有人直接改了 HTML 標記區間內的字典，先不要跑 inject（會覆蓋）。
改跑 `python3 tools/inject-i18n.py extract <tool>` 把 HTML 字典抽回 JSON，
確認內容後再走正常流程。

---

## AI 閱讀區（For AI assistants）

給 AI 助手（Gemini、Muse 等）的明確規則。修改本 repo 任何工具的文字或字典前，
先讀完本區。

### 唯一真相（Source of truth）

- 字典的唯一真相是 `i18n/<tool>.zh.json` / `.en.json` / `.ja.json`。
  The single source of truth for dictionaries is `i18n/*.json`.
- 成品 HTML 的 `I18N:BEGIN` … `I18N:END` 標記區間是**產生出來的**，
  不是編輯來源。The marked region in the HTML is generated output, not a source.
- 繁體中文是原文與 key；`zh.json` 是對照清單，**不注入** HTML。
  Traditional Chinese is the source language and the key; `zh.json` is reference-only and is NOT injected.

### 修改規則（Rules）

1. 改譯文：只改 `i18n/<tool>.<lang>.json`，然後跑
   `python3 tools/inject-i18n.py inject <tool>`。
   To change a translation, edit only the JSON, then run inject.
2. **禁止**直接編輯 HTML 標記區間內的字典；下一次 inject 會覆蓋它。
   Never edit the dictionary inside the I18N markers directly; inject will overwrite it.
3. 新增字串：HTML 加入繁中原文 → `zh.json` 加 key → 每個語言檔加譯文
   （順序一致、placeholder `{a}` 等保留）→ inject。
4. JSON 的 key 與順序不可更動；只改值。Do not rename or reorder keys; edit values only.
5. 譯文禁止包含 `</script>`；腳本會拒絕並不寫入。

### 片段整合（Integrating code fragments）

- 收到基於舊版 HTML 的程式片段時，**不可整檔覆蓋**成品 HTML。
  Never replace a shipped HTML wholesale with a fragment built from an older version.
- 先 diff 字典區間：片段的字典若與 `i18n/*.json` 不一致，以 JSON 為準；
  邏輯 port 完成後重新跑 `inject`，再驗證。
  Diff the dictionary region first; JSON wins on conflict; re-run inject after porting logic.

### 驗證與通過標準（Verification）

修改完成後必須全部通過，才可回報完成：

```sh
python3 tools/inject-i18n.py --check ec10e
python3 tools/inject-i18n.py --check index
python3 tools/inject-i18n.py --check trackball
```

- 三個 `--check` 全部 exit 0（parity、placeholder、重複 key、drift 全過）。
- 二次 `inject` 顯示 already up to date（冪等，成品不變）。
- 開 HTML 切換三語目視或以 DOM 掃描確認：英文無中文殘留、
  日文僅合法漢字、無 `NaN` / `undefined`、判定數值與改版前一致。
- Commit 時 JSON 與注入後的 HTML 必須在同一個 commit 內同步。

### 禁止事項（Prohibited）

- 禁止直接改 HTML 標記區間字典（見規則 2）。
- 禁止只 commit JSON 或只 commit HTML 造成兩者 drift。
- 禁止調整 `TOOLS` 既有語言順序（會讓注入陣列位置錯位）。
- 禁止把字典改成執行期 fetch 載入；成品必須維持單檔、離線可用。
  Do not switch to runtime fetching; shipped HTML must stay single-file and offline-capable.
- 禁止在未跑 `--check` 的情況下宣稱翻譯修改完成。
