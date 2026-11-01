# 遊戲天堂 i-Gamer Django 期中專題起始專案

這份專案是使用原本 `static.zip` 的 HTML/CSS/JS 和遊戲頁整合 Django 的範例。首頁排版大致保留；會員改為 Django session + 密碼雜湊，不再使用 localStorage 模擬。遊戲資料由 Django ORM 讀取，可在 Admin 中修改。

## STEP 1：本地測試（Windows PowerShell）

從解壓縮後的 `igamer_django_starter` 資料夾開啟 VS Code 終端機：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_games
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

網站：`http://127.0.0.1:8000/`；後台：`http://127.0.0.1:8000/admin/`；資料 API：`http://127.0.0.1:8000/api/games/`

注意：本地預設 SQLite 是讓你先確認功能的臨時資料庫，**老師要求的正式資料庫仍需完成 Neon PostgreSQL。**

## STEP 2：連接 Neon PostgreSQL

1. 前往 https://console.neon.tech/ 建立 project。
2. 點 `Connect`，複製 `DATABASE_URL`。此字串含密碼，**不能傳給任何人、不能放在報告、不能上傳 GitHub。**
3. 將 `.env.example` 複製成 `.env`，設定 `DATABASE_URL=你的連線字串`。
4. 再執行 `manage.py migrate`、`manage.py seed_games`、`manage.py createsuperuser`，這時資料會建在 Neon。注意原本 SQLite 的帳號不會自動搬過去。
5. 在 Neon Console 中檢查 tables，登入 Django `/admin/` 新增一筆遊戲，刷新首頁確認同步。

## STEP 3：部署 Render

1. 建立 GitHub 私有 repo，上傳專案內容（不要上傳 `.env`）。
2. Render New → Web Service → Connect repo，Runtime 選 Python。
3. Build Command: `bash build.sh`
4. Start Command: `gunicorn config.wsgi:application`
5. 設定 Render Environment：`DATABASE_URL`（Neon 連線字串）、`SECRET_KEY`（自行產生安全隨機長字串）、`DEBUG=false`，以及視需要設定 `ALLOWED_HOSTS`。
6. 部署成功後開前台 `/` 和管理後台 `/admin/`。可在本地使用同一 Neon DB 建立 superuser，再到雲端後台登入驗證。

> Render 免費方案可能睡眠，示範前請先打開網站。Neon 的用量與方案依官方公告為準。

## 已整合功能

- `/` 首頁、分類搜尋及排序
- `/games/<id>/` 遊戲介紹頁
- `/games/<id>/play/` 遊玩頁
- `/games/<id>/frame/` HTML5 遊戲框架；限制級內容必須經由伺服器年齡檢查
- `/api/games/?q=...&category=...&sort=age` 後端資料查詢與搜尋 API
- `/api/auth/register/` 註冊；`/api/auth/login/` 登入；`/api/auth/logout/` 登出
- `/admin/` 管理遊戲、會員與出生日期

## 注意事項

- 出生日期為自行填寫的資料，非正式身分查驗；分級防護僅是課程示範。
- 原始 5 筆遊戲資料中只有 3 款附有 HTML5 遊戲檔案，其餘保留介紹占位畫面。
- 原始 2048 檔案的 `rating_level` 是 6，顯示卻是 `0+`，這裡將資料修正為 0。
- 新帳號要符合 Django 密碼強度規則（至少 8 字元，不可太常見）。
- 下載的範例與你們實際完成的開發過程需要分別記錄；AI Prompt 作業應提供真實對話和執行截圖，不可偽造歷史。
- 若 Django tests 可以執行：`python manage.py test`。
