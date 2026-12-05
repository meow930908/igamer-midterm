# iGamer 作業二｜第 12 組

在原期中 Django 專案上擴充 Week 10、11、13 的功能。原有 Game/Profile、登入註冊、分級驗證、遊戲搜尋篩選、HTML5 遊戲保留。此包不含 `.env`、原有資料庫、虛擬環境或會員資料；正式 Neon 資料仍留在原資料庫，請勿刪除或重建。

## 1. Windows 本機驗收（先用 SQLite，不碰正式資料）

解壓縮到 Downloads，開啟 PowerShell：

```powershell
cd "$env:USERPROFILE\Downloads\igamer_homework2"
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_games
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

首頁 http://127.0.0.1:8000/；後台 http://127.0.0.1:8000/admin/；統計 http://127.0.0.1:8000/admin/dashboard/ 。第二個 PowerShell 可執行 `manage.py test`（使用 SQLite 測試，避免對正式 Neon 執行測試）。

## 2. Week 10、11 驗收

1. 首頁展開「使用者測試與操作紀錄」，預設停止。選擇「功能驗證」，按開始測試。
2. 搜尋、分類、排序、點擊詳情、開始遊戲（分級正常時）、返回首頁；每次搜尋等待 500ms。頁面頂端會顯示本機和待確認事件數。
3. 計時驗證：目前頁面可見 10 秒、切到其他分頁 20 秒、返回 5 秒，按停止，合計約 15 秒。隱藏與返回會分段記錄，UITracker.read() 或查看紀錄可檢視 `data.visible_ms`。匯出 JSON 可留存佐證。
4. 開發者工具 F12 → Network → Preserve log；找 `/api/events/`，比對 JSON 的 event_id、回應 id 與 Django Admin 同一筆事件；停止後不再新增操作事件。若有待確認事件，待網路恢復重試；強制關閉頁籤、裝置斷電或超出瀏覽器儲存配額時最後紀錄仍可能遺失。
5. 頁尾選擇按讚或倒讚並填寫真實意見，提交 `/api/feedback/`，核對回傳 id 與後台 Feedback。
6. 不要將自測回饋冒充同儕回饋。自測資料用本機 SQLite 或獨立 Neon 測試環境；線上正式同儕測試請使用 peer_test。

## 3. Week 13 Dashboard

以管理員登入 `/admin/`，點選 Dashboard 入口。四項指標、每日趨勢、事件類型排行、頁面事件數、平均可見區段、頁面回饋、規則式分析、近期意見。使用 Chart.js CDN，載入失敗仍提供數值表格。UIEvent 和 Feedback 後台唯讀；可搜尋、篩選。

統計口徑：總事件數並非使用者人數；session_id 為工作階段而非唯一真人；平均可見時間以有效 page_duration 區段為單位；可見時間非注意力或滿意度。篩選測試階段只適用 UIEvent，Feedback 為全部回饋（教師範例欄位未包含 test_phase）。

## 4. 更新 GitHub 與 Render（本機驗收後再做）

- 先備份原本的 Git 專案與 Neon；不要重新建立專案或覆蓋原 `.git`、`.env`。
- 將這份 ZIP 中的 `config/`、`games/`、`static/`、`templates/`、`games_assets/` 及專案根目錄相關檔案複製到原本有 `manage.py` 的 Git 專案。不要把新資料夾當成新的 Git repo。
- 原本 Render 的環境變數 `DATABASE_URL`、`SECRET_KEY` 保留（若先前金鑰外洩請更新），確認 DATABASE_URL 連接正確 Neon 並使用 SSL。正式環境 `DEBUG=false`。
- `git status` 核對未加入 `.env`、`.venv`、`db.sqlite3`，再 `git add .`、`git commit -m "Add homework 2 analytics and feedback"`、`git push origin main`。
- Render 既有 Build Command `bash build.sh`；Start Command `gunicorn config.wsgi:application`。Build 腳本會執行 collectstatic、migrate 與 seed_games（原專案腳本）。既有資料不應清除，但建議先備份並確認 seed_games 行為。
- Render Logs 確認遷移 0002 成功；正式網站重新驗收首頁、行為 API、回饋 API、Dashboard。請不要把 Neon 密碼或連線字串貼到報告。

## 5. 佐證與報告

真實測試截圖：首頁追蹤控制、操作紀錄、可見時間、Network 200 與 id、Neon 或 Django Admin 同 id、成功回饋、Dashboard 四指標五圖、分析及改版建議。作業 PPT 附錄 A 為其他組網站實際互訪，附錄 B 為老師範例網站實際操作與回饋。尚無同儕資料時圖表顯示空白，不製造紀錄。

## 6. 變更範圍與驗證限制

新增 static/tracker.js、feedback.js、dashboard.js、dashboard.css、games/analytics.py、migration 0002、admin templates；擴充原 main.js、style.css、index.html、models/admin/tests/urls/settings。原網站沒有前台圖表切換功能，因此不新增無關的前台圖表切換操作；統計圖表屬管理後台。此版本已做本機 Django 自動測試與 JS 語法檢查，尚未進行真實瀏覽器、Neon 正式連線、Render 部署及同儕互訪驗證。
