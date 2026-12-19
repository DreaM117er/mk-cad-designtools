# i18n 維護說明

成品 HTML 維持單檔、離線可用；翻譯在這裡維護，發布前注入 HTML。

- `<tool>.zh.json`：繁體中文對照清單（key = 原文），**不注入**，是其他語言的對照基準。
- `<tool>.en.json` / `<tool>.ja.json`：譯文，key 與 zh 完全一致、順序相同。
- 新增語言：複製 zh 檔改譯文，在 `tools/inject-i18n.py` 的 `TOOLS` 登記，
  並在該工具 HTML 補語言切換按鈕與偵測。

工具名稱：`ec10e`、`index`、`trackball`（省略時預設 `ec10e`）。

```sh
python3 tools/inject-i18n.py extract index      # HTML 字典 -> JSON（首次/救援）
python3 tools/inject-i18n.py inject  trackball  # JSON -> HTML 標記區間
python3 tools/inject-i18n.py --check ec10e      # 只驗證不寫入（parity/placeholder/drift）
```

HTML 字典區間以 `I18N:BEGIN/END` 標記，**不要直接改該區間**；改譯文請改 JSON 後跑 inject。
