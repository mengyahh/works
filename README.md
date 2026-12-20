# 萌芽 Meng Ya（mengyahh.com）

工作站，靜態網站（GitHub Pages）。部落格和料理紀錄在另一個站 notes.mengyahh.com（repo `mengyahh/mengyahh.github.io`）。

| 內容檔 | 網頁 |
|---|---|
| `content/home.md` | 首頁 `/` |
| `content/about.md` | 關於 `/about/`（能力與經驗） |
| `content/experience.md` | 經歷 `/experience/`（專案經驗） |
| `content/consulting.md` | 組織優化顧問 `/services/consulting/` |
| `content/systems.md` | 微型組織管理系統 `/services/systems/` |
| `content/contact.md` | 聯絡 `/contact/` |
| `content/products/*.md` | 各系統介紹 `/appsheet/<名稱>/` |
| `content/portfolio/*.md` | 作品集 `/portfolio/<名稱>/` |
| `content/redirects.txt` | 舊網址的轉址頁（一行一個：舊網址 新網址） |

日常：改 `content/` 裡的 `.md` → 雙擊 `preview.bat` 預覽 → 雙擊 `publish.bat` 上線。
只需要 Python 3；`scripts/photo.py` 另外需要 Pillow。

`index.html`、`404.html`、`work/`、`blog/`、`cooking/`、`en/`、`ja/`（轉址頁）、`about/`、`experience/`、`services/`、`contact/`、`appsheet/`、`portfolio/`、`sitemap.xml`、`robots.txt`、`CNAME` 是產生出來的檔案，不要直接改。
導覽列、頁首頁尾在 `scripts/build.py`；區塊語法（`::: 類型`）的排版在 `scripts/blocks.py`；樣式在 `assets/css/`（`main.css` 是本站自己的部分）。
