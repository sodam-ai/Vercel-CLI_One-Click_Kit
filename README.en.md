# Vercel CLI One-Click Kit

> A **Korean-first helper** that lets total beginners install Vercel and publish a
> website with **one double-click** — no scary command line required.

- **Vercel**: a service that hosts (deploys) your website/app on the internet for free.
- **This kit**: lets you do that through a **Korean dashboard window with buttons** instead of a black command window.
- Installs with **no admin (UAC) popup** — the Node.js auto-install is admin-free too.

> 🇰🇷 Korean: **[README.md](README.md)** · Step-by-step: **[GUIDE.en.md](GUIDE.en.md)**

---

## ⚡ Quick start (3 steps)

| Step | Do this |
|---|---|
| **1** | Double-click **`시작하기.bat`** ("Start Here") → a **dashboard window** opens |
| **2** | Press the button in the blue **「지금 할 일」** ("Do this now") box: install → log in → pick folder → deploy |
| **3** | Done. The box always shows the next step |

> The on-screen text is Korean; this guide shows each button as it appears, with its meaning.
> Closing the window also stops the kit.

---

## 📋 Prerequisites / required programs

| Item | Required? | Notes |
|---|---|---|
| **Windows 10 / 11** | Required | Windows only. |
| **Internet** | Required | For install, login, deploy. |
| **Node.js 22+** | Auto | If missing, the kit installs a **portable (admin-free)** copy (or guides you to nodejs.org). |
| **Vercel CLI** | Auto | The **「설치하기」** (Install) button sets it up. |
| **Microsoft Edge or Chrome** | Dashboard window | Edge ships with Windows. Without either, the black-window menu opens instead. |
| **Web browser** | For login | Vercel login happens in your browser. |
| **Vercel account** | For login | Create one free in the browser (GitHub/email). |
| **Admin rights** | ❌ Not needed | No UAC popup. |

---

## 📥 Download / install

1. **Get the kit**: if you received a zip, **extract it** into one folder.
2. **Unblock**: Windows may block files from the internet → `시작하기.bat` **auto-unblocks** them. (If not: right-click file → Properties → check **Unblock** → OK)
3. **Install**: double-click `시작하기.bat` → **「설치」** (Install) tab.
   - Step 1: if Node.js is missing → **「자동으로 설치」** (install automatically, no admin) or 「직접 받으러 가기」 (download yourself).
     An old system-wide Node.js has to be updated from nodejs.org.
   - Step 2: **「설치하기」** (Install). Progress is shown in the window — **don't close it** (1–5 min).

> 💡 Blue SmartScreen warning → **More info → Run anyway** (normal for new files).

---

## 🖥️ How to run / first screen

Every `bat` file opens the **dashboard window**; only the first tab differs.

| File | Opens tab | What you do there |
|---|---|---|
| **`시작하기.bat`** (start here) | 시작 (Start) | next step · pick folder · deploy · log in |
| `INSTALL.bat` | 설치 (Install) | install/update Node.js and Vercel |
| `RUN.bat` | 관리 (Manage) | deployments, rollback, env vars, domains, teams |
| `UNINSTALL.bat` | 제거 (Remove) | uninstall Vercel |

The top of the window shows your computer's status (Node.js, Vercel, login, internet).

> Prefer the old **black-window menu**? Run a `bat` file with `--classic`.
> If the dashboard window cannot open, the black-window menu appears **automatically**.

---

## 🧭 Workflow (full flow)

```
시작하기.bat (dashboard window)
   → 설치하기 (Set up), one click        (once: Node.js + Vercel + sign-in, in a row)
   → 폴더 고르기 (Pick folder)
   → 처음 올리기 (First upload)          (you get an address)
   → after changes: 미리보기로 올리기 (preview) → 진짜 공개로 올리기 (go live)
```

> Stuck? Press **「설명서」** (manual) at the top right.

---

## 📂 How to use — Start menu (Korean UI)

| # | Name | What it does |
|---|---|---|
| 1 | **Install** | Installs Vercel CLI (auto-guides Node.js). **If already installed, it just finishes.** |
| 2 | **Use** | Login · Link · **Deploy** · **Advanced** (domains/env/logs/promote) |
| 3 | **Remove** | Cleanly uninstalls (your own code/files are kept) |
| 4 | **Guide** | Opens the beginner guide |
| 5 | **Dashboard** | Opens the Vercel web dashboard |
| 6 | **Diagnose / Fix** | Re-check status + fix errors + verify login |
| 0 | Exit | Closes the window |

---

## 🧰 Full features — the dashboard 「관리」 (Manage) tab

- **Deployments**: list · details · build log · logs · redeploy · promote · rollback · remove · alias
- **Env vars**: list · add · remove · pull to this PC (`.env.local`)
- **Domains**: list · add · DNS records · remove
- **Project**: link · pull settings · run locally (new window) · new project (new window)
- **Account/Team**: who am I · team list · switch team

The black-window menu is still available (`RUN.bat --classic`): `1`–`4` most used · `5`–`10` by group · `11` update · `0` exit.

---

## ⌨️ Command table (menu ↔ real Vercel command)

Pressing a menu item runs the real command for you (no typing needed).

| Action | Real command |
|---|---|
| Preview deploy | `vercel` |
| Production deploy | `vercel --prod` |
| Run locally | `vercel dev` |
| Redeploy | `vercel redeploy` |
| Login / Logout | `vercel login` / `vercel logout` |
| Who am I | `vercel whoami` |
| Teams / Switch | `vercel teams ls` / `vercel switch` |
| Link folder | `vercel link` |
| List / Inspect / Logs | `vercel ls` / `vercel inspect <URL>` / `vercel logs <URL>` |
| Open in browser | `vercel open` |
| Env list/add/remove/pull | `vercel env ls` / `add` / `rm` / `pull` |
| Domains list/add/remove | `vercel domains ls` / `add <domain>` / `rm <domain>` |
| DNS / Alias | `vercel dns ls <domain>` / `vercel alias <URL> <domain>` |
| Promote / Rollback | `vercel promote <URL>` / `vercel rollback <URL>` |
| Remove deploy / Pull settings | `vercel remove <URL>` / `vercel pull` |
| Init / Help / Version | `vercel init` / `vercel help` / `vercel --version` |
| Update | `npm install -g vercel@latest` |

---

## 🌐 Uploading (important)

| Button | When | What happens |
|---|---|---|
| **처음 올리기** (First upload) | First time for a folder | The site is created at an address **anyone can open** |
| **미리보기로 올리기** (Preview) | Afterwards | Temporary URL to check; live site untouched |
| **진짜 공개로 올리기** (Go live) | Afterwards | Visitors see it at once (you can roll back on the 관리 tab) |

**Each button runs as soon as you press it.** There is no confirmation word to type.

- **Site name** (first upload only): already filled in from the folder name, made so it does not clash. **Leave it as it is.**
  If you type the name of a site you already own, you upload **into that site**.
- **Team**: with several teams, the one chosen at sign-in is used. Change it on 관리 (Manage) → 계정과 팀.

> ⚠️ **The first deployment of a new project is public at a real address.** This is Vercel's rule.

**Folders that cannot be uploaded** (so your private files don't become public):
the kit folder, your whole Desktop/Documents/Downloads/Pictures/Videos/Music/user folder, a whole drive,
Windows/program folders, places holding sign-in data (`AppData`, dot-folders such as `.ssh`), and folders whose
parent is linked to Vercel as a repository. For Desktop, Documents and so on, pick the website folder **inside** them.

---

## 🔄 Update (once in a while)

- Dashboard **「설치」** (Install) tab → **「최신 버전으로 업데이트」** (update to latest; a very old version shows an **「업데이트」** button at the top)
- Black-window menu: `RUN.bat --classic` → `11`

> Usually optional — only when errors keep happening or you need new features.

---

## 🗑️ How to remove

- Double-click `UNINSTALL.bat` (or the **「제거」** tab) → press **「제거하기」** (Remove) once.
  (In the black-window menu: press `Y` once.)
- **Your code/files, Node.js and already-published sites are kept.**
- Removes the Vercel CLI (global npm package). The login/config folder (`%USERPROFILE%\.vercel`) is
  deleted **only if you tick 「로그인 정보도 지우기」** (also delete the sign-in).

---

## 🗂️ File / document locations

```
Vercel-CLI_One-Click_Kit/
├─ 시작하기.bat        ← start here (dashboard window)
├─ INSTALL.bat         ← dashboard, Install tab
├─ RUN.bat             ← dashboard, Manage tab
├─ UNINSTALL.bat       ← dashboard, Remove tab
├─ lib/                ← internals (dashboard, black-window menu, Node.js installer)
├─ README.md / README.en.md
├─ 왕초보가이드.md / GUIDE.en.md
├─ README.pdf / README.en.pdf / 왕초보가이드.pdf / GUIDE.en.pdf
├─ LICENSE / NOTICE
└─ .gitattributes / .gitignore
```

**Install locations (for reference):**
- Vercel CLI → `%APPDATA%\npm` (user folder, no admin)
- Auto Node.js (portable) → `%LOCALAPPDATA%\Programs\node-portable`
- Login token → `%APPDATA%\com.vercel.cli\Data\auth.json`

---

## ❓ Troubleshooting

| Symptom | Fix |
|---|---|
| Node.js missing or too old | 설치 tab → **자동으로 설치**, or get **LTS** from [nodejs.org](https://nodejs.org/) |
| A black menu appears instead of the window | That is the fallback; check that Edge or Chrome exists |
| "Connection to the kit was lost" message | Close the window and double-click the `bat` file again |
| Blue SmartScreen warning | **More info → Run anyway** |
| Files seem blocked | the `bat` files auto-unblock; else right-click → Properties → **Unblock** |
| Install keeps failing | **Pause antivirus** (below), retry / check Wi-Fi |
| `vercel` not found | Press **「새로고침」** (refresh), else close and run again |
| Scary English error | A **Korean explanation + next step** appears at the top of the job window |
| Login shows "not confirmed" | 시작 tab → **「내 계정 확인」** (who am I) |
| Arrows don't work in the black-window menu | Use **number key + Enter** |
| The black window looks scary | It just means work is in progress — don't close it |

**💉 If antivirus blocks the install (pause briefly):**
1. Start → **Windows Security**
2. **Virus & threat protection** → **Manage settings**
3. Turn **Real-time protection** off briefly → retry from the 설치 (Install) tab
4. **Turn it back on** when done (important!)

---

## 🔒 Safety / privacy

- Runs **without admin rights**; does not touch system folders.
- The login token is stored by Vercel's official CLI in **your user folder** (the kit does not collect or transmit it).
- The kit **collects and sends no data of its own**. It talks only to Vercel, npm, and nodejs.org (when auto-installing Node.js).
- The dashboard is served **only inside your PC (127.0.0.1)** with a fresh secret token each run.
- Environment variable **values are never shown or logged**.
- Only **what cannot be undone** (deleting a deployment, domain or env var, overwriting an env var) asks once more, with one button.
- Receiving env vars keeps your previous `.env.local` as a **backup** inside the `.vercel` folder.

---

## 📄 License / copyright / commercial use (please read)

**This kit**
- License: **Apache License 2.0**
- Copyright: **Copyright 2026 SoDam AI Studio**
- Commercial use: **allowed**, but you **must** follow Apache-2.0 terms (include the license copy and **`NOTICE`**, state changes, keep copyright/trademark notices). Full text: **[LICENSE](LICENSE)**.

**Third-party tools this kit installs/uses (each separately licensed)**
- **Vercel CLI (`vercel`)** — Copyright Vercel, Inc. / Apache-2.0 / <https://github.com/vercel/vercel>
- **Node.js** — a **trademark (®)** of the OpenJS Foundation; the software is **MIT-licensed** / <https://nodejs.org/>

**Important notices (strict)**
- This kit is an **independent helper**; it is **NOT affiliated with, endorsed by, or sponsored by Vercel, Inc. or the OpenJS Foundation.**
- **"Vercel" is a trademark of Vercel, Inc.** Do not use the trademark as if it were your own product.
- The kit installs the official `vercel` CLI **as-is** from the public npm registry.
- **Your use of Vercel itself is governed by [Vercel's Terms & pricing](https://vercel.com/legal/terms).**
- This kit is provided **"AS IS" without warranty**; you are responsible for your use (Apache-2.0 §7–8).
