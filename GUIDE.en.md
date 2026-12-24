# Beginner Guide — Vercel CLI One-Click Kit

New to computers or the command line? That's fine. Follow the steps in order.
The only thing to remember: **double-click `시작하기.bat`**, then **press the buttons in the window**.
The window is in Korean; this guide shows each button as it appears, with its meaning.

> For full details / command table / license, see **[README.en.md](README.en.md)**.
> 🇰🇷 Korean step-by-step: **[왕초보가이드.md](왕초보가이드.md)**

---

## Step 0. What this kit does

It lets you use **Vercel** (which puts your website on the internet) through a
**Korean dashboard window** instead of a black command window. **No admin (UAC) popup appears.**

**You need beforehand:** Windows 10/11 · internet. (Node.js is installed automatically if missing.)

---

## Get the kit (once)

1. Open <https://github.com/sodam-ai/Vercel-CLI_One-Click_Kit>.
2. Press the green **Code** button → **Download ZIP**.
3. Right-click the file → **Extract All**. Double-clicking **inside** the ZIP does not work.
4. You are ready when you see `시작하기.bat` in the folder.

---

## Step 1. Start

1. Double-click **`시작하기.bat`** in this folder.
2. If a blue SmartScreen warning appears → **More info → Run anyway** (normal for new files).
3. A black window flashes, then the **dashboard window** opens.

> Read the blue **「지금 할 일」** (Do this now) box — it shows the next step. Closing the window stops the kit.

---

## Step 2. Install and sign in (once)

1. Press **「설치하기」** (Set up) in the blue box at the top. (Opening `INSTALL.bat` starts it without a click.)
2. What is needed gets installed one after another. 1–5 minutes; just wait.
3. When your browser opens, **sign in / authorize**.
   (If it doesn't open, press **「로그인 페이지 열기」** — open login page.)
4. The window returns to the start screen by itself.

> No account? Create one free in the browser (GitHub/email).
> If an old system-wide Node.js stops it: 「설치」 tab → 「직접 받으러 가기」, install **LTS**, then reopen the kit.

---

## Step 3. Pick the folder

1. You need a **folder that contains your website files** (e.g. an `index.html`).
2. **「폴더 고르기」** (Pick folder).
   - The window lists **the files inside**. Make sure nothing private is there.
   - Your whole Desktop/Documents/Downloads cannot be chosen — pick the website folder inside.

---

## Step 4. Deploy to the internet

**The first time**, press 🟦 **「처음 올리기」** (First upload) once.

- The **site name** box is already filled in; leave it. (Typing the name of a site you own uploads into that site.)
- ⚠️ The first deployment is **public at a real address** (Vercel's rule).

**After you change something:**

- 🟢 **미리보기로 올리기** (Preview) — temporary URL, live site untouched.
- 🔴 **진짜 공개로 올리기** (Go live) — visitors see it at once (you can roll back on the 관리 tab).

Buttons to **open or copy the address** appear. That's your site!

> 🔧 Domains, env vars, logs and rollback are on the **「관리」** (Manage) tab. Deletions, overwrites, and uploading secret files (`.env`, keys; found by name, up to 4 folders deep) ask once more.

---

## Step 5. Update (occasional)

**「설치」** tab → **「최신 버전으로 업데이트」** (update to latest).

> Usually optional — only when errors keep happening or you need new features.

---

## Step 6. Remove (uninstall)

1. Double-click `UNINSTALL.bat` (or the **「제거」** tab).
2. Press **「제거하기」** (Remove) once. (In the black-window menu: `Y`.)
3. **Your code/files, Node.js and published sites are kept.**
   To also delete the sign-in and config folder, tick 「로그인 정보도 지우기」 first.
   (In the black-window uninstall the config folders **are deleted unless you press `N` within 5 seconds.**)

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Node.js missing or too old | 설치 tab → auto install, or get LTS from nodejs.org |
| Blue SmartScreen warning | More info → Run anyway |
| A black menu appears instead of the window | It's the fallback; you can use it by number |
| "Connection lost" message | Close the window, double-click the `bat` file again |
| Install keeps failing | **Pause antivirus** (below), retry / check Wi-Fi |
| `vercel` not found | Press 「새로고침」 (refresh), else close and run again |
| Scary English error | Follow the **Korean explanation** at the top of the job window |

**💉 If antivirus blocks the install:**
Start → **Windows Security** → **Virus & threat protection** → **Manage settings** → turn
**Real-time protection** off briefly → retry from the 설치 tab → **turn it back on** when done.

---

## Where are the files?

- **Always start with** `시작하기.bat` (this folder).
- Docs: `README.md`(KO)·`README.en.md`(EN)·`왕초보가이드.md`(KO)·`GUIDE.en.md`(EN) + PDFs.
- Vercel installs to `%APPDATA%\npm`; portable Node to `%LOCALAPPDATA%\Programs\node-portable`.

---

## One-page summary

```
Double-click 시작하기.bat → dashboard window
   → 설치하기 (set up)              (once: install + sign-in)
   → 폴더 고르기 (pick folder)
   → 처음 올리기 (first upload)      (later: preview → go live)
```

Stuck? Read the **「지금 할 일」** box at the top.

---

## 📄 License (summary)

- This kit: **Apache-2.0** © 2026 SoDam AI Studio (commercial use allowed; keep `NOTICE` etc.).
- Vercel CLI: Apache-2.0 © Vercel Inc. / Node.js: OpenJS Foundation trademark (MIT).
- This kit is **NOT affiliated with or endorsed by Vercel**; using Vercel follows **Vercel's Terms & pricing**.
- Vercel's **free Hobby plan is for personal, non-commercial use only**. A site that earns money needs a paid plan.
- This is for reference only and no legal effect is guaranteed. For important decisions, consult a lawyer.
- See the License section in **[README.en.md](README.en.md)** and **[LICENSE](LICENSE)·[NOTICE](NOTICE)**.
