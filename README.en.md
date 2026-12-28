# Vercel CLI One-Click Kit (Vercel 원클릭 키트)

[한국어 (primary)](README.md) · **English**

A Windows helper that lets you put your website on the internet (deploy it) and manage it with **buttons** instead of typed commands. Double-click `시작하기.bat` and a dashboard window opens.

> This kit is an **unofficial tool** made by SoDam AI Studio. It is not a product of Vercel, Inc., and is not approved, endorsed or sponsored by Vercel.

![Dashboard start screen. Status chips for Node.js, Vercel and sign-in at the top, then "do this now", the folder to upload, upload to the internet, and the Vercel account.](docs/images/dashboard-start.png)

*The folder name and version numbers on screen are examples. The screens are in Korean; this document shows each button as it appears, followed by its meaning.*

> **What this document describes:** the code as of 2026-12-28. The latest published release is **v3.0.2**; what changed in each version is listed in [section 20](#20-change-summary). Outside facts such as prices and terms were checked on official pages the same day and can change.

---

## Table of contents

**New users**

1. [About the project](#1-about-the-project)
2. [Main features](#2-main-features)
3. [What you need first](#3-what-you-need-first)
4. [Required programs and download addresses](#4-required-programs-and-download-addresses)
5. [How to download the kit](#5-how-to-download-the-kit)
6. [Quick start](#6-quick-start)
7. [Installation](#7-installation)
8. [How to run it](#8-how-to-run-it)
9. [Settings](#9-settings)
10. [How to use it](#10-how-to-use-it)

**How it works and safety**

11. [What happens inside](#11-what-happens-inside)
12. [Commands](#12-commands)
13. [Workflow](#13-workflow)
14. [Architecture](#14-architecture)
15. [Security and data flow](#15-security-and-data-flow)
16. [Files and documents](#16-files-and-documents)

**Help and maintenance**

17. [Problems and errors](#17-problems-and-errors)
18. [Frequently asked questions](#18-frequently-asked-questions)
19. [Update and uninstall](#19-update-and-uninstall)
20. [Change summary](#20-change-summary)

**Developers and administrators**

21. [Test, build and release](#21-test-build-and-release)

**Read this too**

22. [License, copyright and commercial use](#22-license-copyright-and-commercial-use)

> **Do the diagrams show up as code?** The charts in sections 13–15 use a format called `mermaid`. A place that supports the format, such as the GitHub repository page, draws them as pictures; a program such as Notepad shows the code. In that case open the file on GitHub, look at the included [README.en.pdf](README.en.pdf), or read the **table** right under each chart, which says the same thing.

---

## 1. About the project

| Word | Plain meaning |
|---|---|
| **Deploy** | Putting the website on your computer onto the internet so others can see it |
| **Vercel** | An online service that does that (company: Vercel, Inc.) |
| **Vercel CLI** | The official program that controls Vercel with typed commands |
| **Node.js** | The base program Vercel CLI needs in order to run |
| **This kit** | A helper that installs and uses the above through Korean buttons |
| **CLI** | A program you use by typing commands |
| **PowerShell, terminal** | The Windows window where you type commands |
| **Extract (unzip)** | Taking the files out of a ZIP file into an ordinary folder |
| **Administrator rights** | The permission Windows asks for when something changes the whole computer. This kit normally does not need it |
| **Token** | A long string that proves you are signed in. Like a password, never show it to others |
| **Environment variable** | A setting kept separately instead of being written in your code (e.g. an API key) |
| **Domain, DNS** | Your own internet address such as `example.com`, and the setting that connects that address to a real server |
| **Git, repository** | A tool that records changes to files, and the store that holds those records |

**Who it is for:** people who have website files (for example `index.html`) but are not comfortable with a command window.

**What it does not do:** it does not build a website for you, does not pay any fee for you, and does not change the Vercel service itself.

---

## 2. Main features

| Area | What you can do |
|---|---|
| Install | Install Node.js (if missing, without an administrator prompt) and Vercel CLI; update |
| Sign-in | Sign in to Vercel in your browser, check your account, sign out |
| Upload | First upload, upload as preview, go live |
| Deployments | List, details, build log, runtime log, redeploy, promote, roll back, delete, attach an address |
| Environment variables | List, add, delete, download to your PC |
| Domains | List, add, view DNS records, delete |
| Project | Link, download settings, run locally, create a new project |
| Teams | List teams, switch team |
| Remove | Uninstall Vercel CLI, optionally delete the sign-in data too |
| Safety | Blocks risky folders, warns about secret files, asks again only for things that cannot be undone |

The screens are **in Korean**. Messages from Vercel itself are in English, with a Korean explanation at the top of the job window.

---

## 3. What you need first

### Required

| Item | Details |
|---|---|
| **Windows 10 or 11 (64-bit)** | Windows only. It does not run on macOS, Linux, phones or tablets. At the time of writing it was checked directly on **Windows 11**; Windows 10 was not checked this time. |
| **A computer** | x64 or ARM64 processor. No separate minimum specification is defined. 32-bit Windows was not checked and the automatic Node.js install may fail there. |
| **Internet** | Needed to install, sign in and upload. |
| **Free disk space** | Measured on one PC on 2026-12-28, the installed size was about 115MB for Node.js and about 145MB for Vercel CLI. It varies by version. |
| **Vercel account** | You can create one in the browser while signing in. |
| **A website folder** | For example a folder containing `index.html` |

### Optional

| Item | When |
|---|---|
| **Your own domain** (e.g. `example.com`) | When you want your own address instead of the free `...vercel.app` one (domains usually cost money) |
| **GitHub account** | When you want to create the Vercel account with GitHub |

**Administrator rights are not needed.** In a normal install no "allow this app to make changes" prompt appears.

---

## 4. Required programs and download addresses

| Program | Needed? | Version | Install it yourself? | Official address | Price |
|---|---|---|---|---|---|
| Windows PowerShell 5.1 | Required | 5.1 | No (part of Windows) | — | Included with Windows |
| Node.js (with npm) | Required | **22 or newer** | No. The kit installs it if missing | <https://nodejs.org/> | Free |
| Vercel CLI | Required | Latest is installed | No. The 「설치하기」 (set up) button installs it | <https://vercel.com/docs/cli> | The program is free |
| Microsoft Edge or Google Chrome | Optional | Current recommended | Edge usually ships with Windows | <https://www.microsoft.com/edge>, <https://www.google.com/chrome/> | Free |
| Git | Optional | Any | Only to get the kit with `git clone` | <https://git-scm.com/download/win> | Free |

If **neither** Edge nor Chrome is present, a black-window menu opens instead of the dashboard.

**Node.js version:** the kit uses 22 or newer as its baseline. Node.js 20 reached end of life on 2026-03-24; 22, 24 and 26 are long-term support (LTS) releases ([nodejs.org](https://nodejs.org/en/about/previous-releases), checked 2026-12-28).

**Price of the Vercel service:** a free program (CLI) is not the same as a free **service**. The base prices on the pricing page on 2026-12-28 were **Hobby $0 per month, Pro $20 per month, Enterprise by quote**, and usage and other items can add charges. Under Vercel's terms the free Hobby plan is for **personal or non-commercial use only**. Commercial use needs a paid plan. Prices can change; see <https://vercel.com/pricing> and <https://vercel.com/legal/terms>.

---

## 5. How to download the kit

### Way A. ZIP file (recommended for first-timers)

1. Open <https://github.com/sodam-ai/Vercel-CLI_One-Click_Kit>.
2. Press the green **Code** button → **Download ZIP**.
3. Right-click the file → **Extract All**. For example to `C:\Users\yourname\Vercel-Kit`.
4. It is fine if you see `시작하기.bat` in the folder.

The ZIP does not contain the developer folders `tests` and `tools`. That is expected.

> Double-clicking inside the ZIP **without extracting** does not work.
>
> **You can also use the Releases page:** download **Source code (zip)** from the [latest release](https://github.com/sodam-ai/Vercel-CLI_One-Click_Kit/releases/latest). The dashboard window in this document is included from `v3.0.0`. Releases up to `v3.0.1` had defects that could skip the secret file warning, so get **`v3.0.2` or newer**.

### Way B. Git (for developers)

In PowerShell, go to where you want it and run:

```powershell
git clone https://github.com/sodam-ai/Vercel-CLI_One-Click_Kit.git
```

With Git you also get the developer folders `tests` and `tools`. Afterwards open the `Vercel-CLI_One-Click_Kit` folder; `시작하기.bat` is inside.

---

## 6. Quick start

**Have ready:** internet, the extracted kit folder, and the website folder you want to upload (a folder containing `index.html`). You can create the Vercel account on the browser screen in step 2.

| Step | Do this | You should see | If not |
|---|---|---|---|
| **1** | Double-click `시작하기.bat` | A black window flashes, then the dashboard window opens | Check that you extracted the ZIP ([section 17](#17-problems-and-errors)) |
| **2** | **「설치하기」** (set up) in the blue box → allow sign-in in the browser | `Node.js …`, `Vercel …`, `로그인됨` (signed in) with green dots at the top | **로그인 페이지 열기** (open sign-in page) in the job window |
| **3** | **「폴더 고르기」** (pick folder) → **「처음 올리기」** (first upload) | 「올리기가 끝났어요」 (upload finished) and a **사이트 열기** (open site) button | Read the Korean explanation at the top of the job window |

> **Warning:** the first upload creates a **real address anyone can see**. Check first that the folder has no files with passwords or personal data.

---

## 7. Installation

### 7-1. Windows warnings you may see the first time

- Blue **SmartScreen** window ("Windows protected your PC"): **More info** → **Run anyway**. New files from the internet can trigger it. Continue only if you got the files from the official repository above.
- File blocked: right-click → **Properties** → tick **Unblock** at the bottom → **OK**. Once the kit has run, it unblocks its own `bat` files and `lib` folder.

### 7-2. Installing Node.js and Vercel CLI

![Install tab: step 1 for Node.js and step 2 for the Vercel program.](docs/images/dashboard-install.png)

| Step | Where | Press | Good result | If not |
|---|---|---|---|---|
| 1 | 「설치」 (install) tab, step 1 | **자동으로 설치** (install automatically; enabled only if Node.js is missing or too old) | "Node.js … 설치 완료" (installed), then step 2 starts by itself | Use 「직접 받으러 가기」 (get it myself), install **LTS**, close the window and run again |
| 2 | 「설치」 tab, step 2 | **설치하기** (set up) | Takes 1–5 minutes, then moves on to signing in | Check the internet; see [section 17](#17-problems-and-errors) |
| 3 | 「시작」 (start) tab | **로그인** (sign in) | After you allow it in the browser the job window closes and the 「시작」 screen shows 「로그인됨」 (signed in) | **로그인 페이지 열기** (open sign-in page) in the job window |

The **「설치하기」** button in the blue box of `시작하기.bat` runs 1→2→3 in a row. Opening `INSTALL.bat` starts it without a click. Pressing the button of step 1 or 2 also continues with the later steps, and the job window closes by itself when everything is done.

**If an old Node.js (below 22) is already installed system-wide**, the automatic install does not replace it. Install LTS from <https://nodejs.org/>.

**Where things are installed**

| What | Where |
|---|---|
| Automatically installed Node.js | `%LOCALAPPDATA%\Programs\node-portable` |
| Vercel CLI | `%APPDATA%\npm` on a PC where Node.js was installed with the official installer; on a PC using the Node.js the kit installed, usually inside the `node-portable` folder above |

> `%LOCALAPPDATA%` and similar are Windows shorthand for your user folders. Paste them into the File Explorer address bar to open them.

---

## 8. How to run it

**Double-click** a `bat` file in the kit folder. They all open the same dashboard; only the first tab differs.

| File | Opens on | For |
|---|---|---|
| **`시작하기.bat`** (start here) | 시작 (start) | What to do now, pick folder, upload, sign in |
| `INSTALL.bat` | 설치 (install) | Install and update Node.js and Vercel |
| `RUN.bat` | 관리 (manage) | Deployments, environment variables, domains, teams |
| `UNINSTALL.bat` | 제거 (remove) | Remove Vercel |

**Closing the window** stops the kit. An upload or install in progress is finished first. A waiting sign-in or a log view stops right away.

### Buttons at the top of the screen and by the folder

| Button | What it does |
|---|---|
| **설명서** (guide) | Opens the included PDF walk-through in Korean (`왕초보가이드.pdf`) |
| **내 Vercel 페이지** (my Vercel page) | Opens your Vercel dashboard (`vercel.com/dashboard`, visible after sign-in) in your browser |
| **새로고침** (refresh) | Checks the install and sign-in state again |
| **열어 보기** (open) | Opens the chosen folder in File Explorer |

### Black-window menu (optional)

For those who prefer the old style, or if the dashboard does not open. Open the kit folder in File Explorer, type `powershell` in the **address bar** and press Enter, then type this in the window that opens and press Enter.

```powershell
.\RUN.bat --classic
```

`--classic` works with `시작하기.bat`, `INSTALL.bat` and `UNINSTALL.bat` too. On a computer where the dashboard cannot open, the black-window menu appears automatically.

---

## 9. Settings

**There is no settings file to edit.** Everything is chosen on screen.

| Setting | Where | Notes |
|---|---|---|
| Folder to upload | 「시작」 tab → **폴더 고르기** | The last folder is remembered |
| Site name | A box shown only for the first upload | Already filled in. Lower-case letters, digits, `-` `.` `_`. Typing the name of a site you own **uploads into that site** |
| Team | 「관리」 (manage) tab → accounts and teams | Only if you have several teams |
| Environment variables | 「관리」 tab → environment variables | Values that must not be written in code, such as API keys. Only for a folder linked to a project |
| Files not to upload | `.vercelignore` in your website folder | One file name per line, saved as **UTF-8** (Notepad's default) |

**Adding an environment variable:** type the name (e.g. `API_KEY`) → choose the environment (production / preview / development) → type the value → **추가** (add). The value is not shown or logged. A **multi-line value** (such as a private key) cannot be entered here; add it on vercel.com under project → Settings → Environment Variables.

**Example `.vercelignore`** (a file you create in your website folder)

```text
.env
secret-notes.txt
```

> **Still warned about a secret file you listed?** Vercel may read the file or the rule differently than you expect. Files made with PowerShell often get a BOM or UTF-16, and Vercel then does not understand the first line (or any line). Save it as **UTF-8** in Notepad and write one file name per line. The kit **warns** whenever it has not confirmed that Vercel reads a rule the same way.

**Windows PATH** does not need to be set by hand. When the kit installs Node.js it registers it only in **your user PATH**.

**Internal environment variables (for developers):** `VKIT_DIR`, `VKIT_ROOT` and `VKIT_TAB` only pass values inside the kit while it runs. You do not set them and they do not stay on the computer.

**Turning off Vercel CLI usage statistics (optional):** Vercel CLI sends usage statistics (telemetry) to Vercel by default. To stop that, after Vercel is installed run this in PowerShell. Setting the environment variable `VERCEL_TELEMETRY_DISABLED=1` also turns it off ([official page](https://vercel.com/docs/cli/about-telemetry)):

```powershell
vercel telemetry disable
```

If you get an error that `vercel.ps1` cannot be loaded because `running scripts is disabled on this system`, type `vercel.cmd` instead of `vercel`.

---

## 10. How to use it

### 10-1. Everyday user: first upload

1. Double-click `시작하기.bat`.
2. Under 「1. 올릴 폴더」 (folder to upload) press **폴더 고르기** and choose your website folder.
   - **Good:** the names of the files and folders **directly inside** are listed in small labels (up to 40). What is inside subfolders is not shown, so use **열어 보기** (open) to check that nothing private is there.
   - **Red notice:** this folder cannot be uploaded ([see below](#10-3-folders-that-cannot-be-uploaded-and-secret-files)).
3. Under 「2. 인터넷에 올리기」 (upload to the internet) leave the **site name** as it is and press **처음 올리기**.
4. The job window shows progress. Wait until it ends.
   - **Good:** "올리기가 끝났어요" with **사이트 열기** (open site) and **주소 복사** (copy address).

### 10-2. Everyday user: uploading again after changes

| Button | Result | When |
|---|---|---|
| **미리보기로 올리기** (preview) | A temporary address; the live site stays | To check first (recommended) |
| **진짜 공개로 올리기** (go live) | Visitors see the change at once | After you have checked |

If something went wrong: 「관리」 tab → **배포 목록** (deployment list) → click the address to go back to → **이 버전으로 되돌리기** (roll back to this version). On the free Hobby plan you can only go back to **the production version just before the current one** ([Vercel documentation](https://vercel.com/docs/instant-rollback), checked 2026-12-28). After a rollback the production address is no longer assigned automatically, so if a new upload does not change the site, **promote** that deployment.

### 10-3. Folders that cannot be uploaded, and secret files

**Blocked folders** (so your files are not published by mistake): the kit folder; the Desktop, Documents, Downloads, Pictures, Videos, Music, OneDrive or user folder **itself**; a whole drive; Windows, program and `ProgramData` folders; places holding sign-in data (`AppData`, dot folders such as `.ssh` directly under your user folder); folders whose parent is linked to Vercel as a repository; network folders (NAS, shared folders, network drives); shortcut (junction) folders or virtual drives whose real location cannot be found out. A folder used only for your website **inside** Desktop, Documents or OneDrive can be chosen.

**Secret file check:** if the folder or its subfolders contain files such as `.env`, `.pem` or private keys, you are asked once more before uploading. You are also told and asked when the check could not be finished, because there are very many files and folders (more than about 20,000) or some folder cannot be read. Up to 5 names are listed; if there are more, you see 「외 더 있어요」 (and more).

![Secret file confirmation: two file names with 취소 (cancel) and 그래도 올리기 (upload anyway) buttons.](docs/images/dashboard-secret-confirm.png)

It searches by file **name**, so it cannot catch every secret. Passwords written inside your code are yours to check. Vercel does not upload `.env.local` in the first place. A `!` (re-include) line in `.vercelignore` can bring it back, so the kit then warns about `.env.local` too.

### 10-4. Administrator: deployments on the 「관리」 tab

**Have ready:** installed and signed in. Everything from 10-4 to 10-8 is on the 「관리」 (manage) tab. The job window shows Vercel's English message and one line in Korean.

![Manage tab: deployments, environment variables, domains, project, accounts and teams.](docs/images/dashboard-manage.png)

1. Press **배포 목록** and address buttons appear under the result. Click one to fill the 「배포 주소」 (deployment address) box.
2. Then press **상세 정보** (details) / **빌드 기록** (build log) / **실행 기록** (runtime log) / **다시 올리기** (redeploy) / **공개로 승격** (promote) / **이 버전으로 되돌리기** (roll back) / **삭제** (delete).
3. The **runtime log** covers the last 30 minutes and works only when the chosen folder is **linked** to a Vercel project.
4. Typing an address in the 「배포 주소」 (deployment address) box and pressing **삭제** (delete) removes **that one** deployment. If you type a **project name** instead of an address, **the project itself** is deleted: its deployments, domains, environment variables and settings are all gone and **this cannot be undone** ([Vercel documentation](https://vercel.com/docs/projects/managing-projects)). The confirmation box also says that the whole project will be deleted. In releases **up to `v3.0.1`**, however, it only says 「모든 배포가 지워져요」 (all deployments will be deleted), so take extra care with that version.
5. Type an address such as `www.example.com` in the 「붙일 주소」 (address to attach) box and press **위 배포에 이 주소 붙이기** (attach this address to the deployment above).

**Good:** "잘 됐어요" (done); for redeploy, "올리기가 끝났어요" (upload finished). **If not:** check that the 「배포 주소」 box matches an address from 「배포 목록」.

### 10-5. Environment variables (secret values)

**Have ready:** the folder chosen on the 「시작」 tab must be **linked** to a Vercel project, that is, a folder you have uploaded once or pressed 「프로젝트 연결」 (link project) on.

| You want to | Press | Good result | If not |
|---|---|---|---|
| See the registered names | **목록** (list) | An English table with the names | Check that the folder is linked |
| Add one | Fill in name, environment and value, then **추가** (add) | "잘 됐어요" (done) | Names use letters, digits and `_` only and do not start with a digit. Values up to 64KB |
| Change a value | Fill in as above, tick 「이미 있으면 덮어쓰기」 (overwrite) → **추가** → confirm | The new value replaces the old | Check that the box is ticked |
| Delete one | Choose name and environment, **삭제** (delete) → confirm | "잘 됐어요" | Check name and environment with 「목록」 |
| Download to your PC | **내 PC로 받기 (.env.local)** | `.env.local` appears in the folder (it holds **development** values only, whatever environment is selected); the previous file is backed up in `.vercel` | Check that the folder is writable |

### 10-6. Domains (your own address)

**Have ready:** a domain you already bought (usually not free). Adding it needs a folder linked to a Vercel project.

| You want to | Press | Good result | If not |
|---|---|---|---|
| See your domains | **내 도메인 목록** (my domains) | An English list | Check you are signed in |
| Connect to your site | Type `example.com` in the domain box → **이 폴더 프로젝트에 추가** (add to this folder's project) | "잘 됐어요" and Vercel's English instructions | Check that the folder is linked |
| See DNS records | Type the domain → **DNS 기록 보기** (view DNS records) | The records Vercel manages for that domain | If another company manages the domain, look there |
| Remove | Type the domain → **삭제** → confirm | "잘 됐어요" | Type the name exactly |

> If you bought the domain elsewhere, you must change the **DNS settings at that company** as the English instructions shown on adding tell you. It can take a while to take effect.
>
> In releases **up to `v3.0.1`**, 「이 폴더 프로젝트에 추가」 only registers the domain on your account. With that version, connect it on vercel.com under project → **Settings → Domains**.

### 10-7. Project (the chosen folder)

| Press | What it does | Have ready |
|---|---|---|
| **프로젝트 연결** (link project) | Links the folder to a Vercel project without uploading, using the site name on the 「시작」 tab | A chosen folder |
| **설정 받아오기** (download settings) | Downloads the linked project's settings into the folder's `.vercel` | A linked folder |
| **내 PC에서 미리 실행 (새 창)** (run locally) | Runs `vercel dev` in a black window. You may have to answer English questions. Close the window to stop | A chosen folder |
| **새 프로젝트 만들기 (새 창)** (new project) | Runs `vercel init` in a black window; the example you pick is put in **a new folder inside** the chosen one. Choose that new folder when you upload | A chosen folder |

### 10-8. Accounts and teams

| You want to | Press |
|---|---|
| Check the signed-in account | **내 계정 확인** (check account) |
| See your teams | **팀 목록** (team list) |
| Switch team | Type the English name used in addresses (e.g. `my-team`) in the 「팀 이름」 box → **이 팀으로 바꾸기** (switch to this team) |

### 10-9. When does it ask again?

| Asked | Why |
|---|---|
| Delete deployment, domain or environment variable | Cannot be undone |
| Overwrite an environment variable | The old value is lost |
| Upload a folder with secret files | An upload cannot be taken back |

Every other button **runs as soon as you press it**. There are no confirmation words to type. A running job can be stopped with **중지** (stop) in the job window; what already reached Vercel may not be undone.

---

## 11. What happens inside

1. The `bat` file runs `lib\open_dashboard.ps1`.
2. That script quietly starts a small internal server (`lib\dash_server.ps1`) reachable **only from your own computer**.
3. The server opens Edge or Chrome as an **app window** and shows the screen (`lib\dashboard.html`). It uses a temporary browser profile, so your usual history and extensions are not mixed in.
4. When you press a button, the server checks the request, runs Vercel CLI or npm, and shows the output.
5. When you close the window, the server deletes its temporary files and exits.

---

## 12. Commands

You never type these. The table shows which command each button runs for you. (The dashboard adds `--no-color` to the Vercel work commands, but not to npm install and uninstall or to commands opened in a new window.)

| Button on screen | Command that runs |
|---|---|
| Set up / update to latest | `npm install -g vercel@latest --no-fund --no-audit` |
| Sign in / sign out / check account | `vercel login` / `vercel logout` / `vercel whoami` |
| First upload (not linked yet) | `vercel link --yes --project <name>` then `vercel deploy --yes` |
| Preview | `vercel deploy --yes` |
| Go live | `vercel deploy --prod --yes` |
| Deployment list / details | `vercel ls` / `vercel inspect <address>` |
| Build log / runtime log | `vercel inspect <address> --logs` / `vercel logs --deployment <address>` |
| Redeploy | `vercel redeploy <address>` |
| Promote / roll back | `vercel promote <address> --yes` / `vercel rollback <address> --yes` |
| Delete | `vercel remove <address> --confirm-name <address>` |
| Attach an address | `vercel alias set <address> <domain>` |
| Env list / download | `vercel env ls` / `vercel env pull --yes` |
| Env add / delete | `vercel env add <name> --environment <env> --yes` (`--force` is added to overwrite) / `vercel env rm <name> --environment <env> --confirm-name <name>` |
| Domain list / add / delete | `vercel domains ls` / `vercel domains add <domain> <project>` / `vercel domains rm <domain> --confirm-name <domain>` |
| DNS records | `vercel dns ls <domain>` |
| Link project / download settings | `vercel link --yes --project <name>` / `vercel pull --yes` |
| Run locally / new project | `vercel dev` / `vercel init` (new black window) |
| Team list / switch | `vercel teams ls` / `vercel switch <team>` |
| Remove | `vercel logout` then `npm uninstall -g vercel --no-fund --no-audit` |

Parts in angle brackets like `<address>` are replaced with real values. If a team is selected, `--scope <team>` is added to the link command.

To type them yourself, open PowerShell in your **website folder**. If you are new, the buttons are the safer way. If you get an error that `vercel.ps1` cannot be loaded because `running scripts is disabled on this system`, type `vercel.cmd` instead of `vercel`.

### Black-window menu (`RUN.bat --classic`)

`1`–`4` common actions · `5`–`10` groups · `11` update · `0` exit. In this menu you answer Vercel CLI's own questions.

---

## 13. Workflow

**Figure 1. From first install to going live**

The order of buttons from first install to going live.

```mermaid
flowchart TD
    A["Double-click 시작하기.bat"] --> B["Dashboard window opens"]
    B --> C{"Installed and signed in?"}
    C -->|"No"| D["Press 설치하기 (set up)"]
    D --> E["Allow sign-in in the browser"]
    E --> F["폴더 고르기 (pick folder)"]
    C -->|"Yes"| F
    F --> G{"First upload of this folder?"}
    G -->|"Yes"| H["처음 올리기 (first upload) : public address"]
    G -->|"No"| I["미리보기로 올리기 (preview)"]
    I --> J{"Is the result OK?"}
    J -->|"Yes"| K["진짜 공개로 올리기 (go live)"]
    J -->|"No"| L["Fix it on your computer"]
    L --> I
    H --> M["When you change something later"]
    M --> L
```

| Step | What | Next |
|---|---|---|
| 1 | Double-click `시작하기.bat` → dashboard window | 2 |
| 2 | If not installed or signed in, press set up and allow in the browser | 3 |
| 3 | Pick the folder | 4 the first time, otherwise 5 |
| 4 | First upload → a public address is created | 5 after later changes |
| 5 | After changes, check with preview | 6 if fine, otherwise fix and repeat 5 |
| 6 | Go live | End |

---

## 14. Architecture

**Figure 2. Files and connections**

Which file does what, and what it connects to.

```mermaid
flowchart LR
    subgraph PC["Your computer"]
        BAT["4 bat files"] --> OPEN["Window opener<br/>open_dashboard.ps1"]
        OPEN --> SRV["Internal server<br/>dash_server.ps1"]
        SRV <--> WIN["Dashboard window<br/>dashboard.html"]
        SRV --> RULE["Folder safety check<br/>folder_rules.ps1"]
        SRV --> NODEI["Node.js installer<br/>install_node.ps1"]
        SRV --> CLI["Vercel CLI and npm"]
        BAT -.->|"window cannot open, or --classic"| CON["Black-window menu"]
        CON --> RULE
        CON --> CLI
        CON --> NODEI
    end
    subgraph NET["Internet"]
        NODEORG["nodejs.org"]
        NPM["npm registry"]
        VERCEL["Vercel servers"]
    end
    NODEI --> NODEORG
    CLI --> NPM
    CLI --> VERCEL
```

| Part | File | Job | Connects to |
|---|---|---|---|
| Start files | `시작하기.bat`, `INSTALL.bat`, `RUN.bat`, `UNINSTALL.bat` | Open the dashboard, fall back to the black menu | Window opener, black menu |
| Window opener | `lib\open_dashboard.ps1` | Starts the internal server and waits for it | Internal server |
| Internal server | `lib\dash_server.ps1` | Checks requests and runs commands | Window, safety check, CLI |
| Dashboard window | `lib\dashboard.html` | Buttons and notices | Internal server |
| Folder safety check | `lib\folder_rules.ps1` | Blocks risky folders, finds secret files | Internal server, black menu |
| Node.js installer | `lib\install_node.ps1` | Downloads the official file, checks it is intact (SHA-256), installs | nodejs.org |
| Black-window menu | `RUN.bat`, `lib\start.ps1`, `lib\classic.ps1` | The same work as a text menu | Safety check, Node.js installer, CLI |
| Vercel CLI and npm | External programs | Run upload and management commands, install the CLI | Vercel servers, npm registry |

---

## 15. Security and data flow

### 15-1. When you press upload

**Figure 3. Information flow of an upload**

Where information goes for one upload.

```mermaid
sequenceDiagram
    participant U as You
    participant W as Dashboard window
    participant S as Internal server
    participant C as Vercel CLI
    participant V as Vercel servers
    U->>W: Press the upload button
    W->>S: Read the folder again
    S-->>W: Folder info and secret file names
    opt Secret files found
        W-->>U: Ask whether to include them
        U->>W: Upload anyway
    end
    W->>S: Run request with secret ticket
    S->>S: Check ticket, address and folder
    S->>C: Run the command
    C->>V: Upload the files in the folder
    V-->>C: Site address
    C-->>S: Output text
    S-->>W: Result
    W-->>U: Open site, copy address
```

| Step | Who → whom | What |
|---|---|---|
| 1 | You → window | Upload button |
| 2 | Window ↔ internal server | Re-read the folder, check for secret file names |
| 3 | (If found) window ↔ you | Cancel, or "upload anyway" |
| 4 | Window → internal server | Run request with a **secret ticket (token)** that is new on every launch |
| 5 | Internal server | Checks the ticket, the address and that the folder is safe |
| 6 | Internal server → Vercel CLI → Vercel | Links the project the first time, then uploads the folder's files |
| 7 | On the way back | Site address and output appear on screen |

### 15-2. When you sign in

**Figure 4. Sign-in flow**

Where the sign-in data is kept.

```mermaid
sequenceDiagram
    participant U as You
    participant S as Kit
    participant C as Vercel CLI
    participant B as Your browser
    participant V as Vercel servers
    U->>S: Sign-in button
    S->>C: Run vercel login
    C->>V: Start sign-in
    C-->>S: Sign-in page address
    S->>B: Open that address
    U->>B: Sign in and allow
    B->>V: Approval
    V-->>C: Sign-in complete
    C->>C: Save in your user folder
```

| Step | What |
|---|---|
| 1 | The sign-in button makes the kit run `vercel login` |
| 2 | Vercel CLI gives a sign-in page address and the browser opens |
| 3 | You sign in and allow **in the browser**. The kit never receives your password |
| 4 | Vercel CLI stores the sign-in data (token) on your PC (usually `%APPDATA%\com.vercel.cli\Data\auth.json`) |

### 15-3. What the kit reads and stores

| Item | Detail |
|---|---|
| Reads | **Whether** that sign-in file holds a token, the selected team name, file names in the chosen folder and its Vercel link data (`.vercel`), `.vercelignore` and `.nowignore`, and the contents of `.npmrc` (whether it holds a sign-in token) |
| Stores | In `%LOCALAPPDATA%\Vercel-OneClick-Kit\`: the last folder path and a mark for folders you have uploaded |
| Temporary files | `%TEMP%\vercel-kit-…` (deleted when the window closes) |
| Backup | Before downloading environment variables **in the dashboard**, the existing `.env.local` is copied into the folder's `.vercel\`, which is never uploaded. The black-window menu has no such backup |
| Sent to the kit's author | **Nothing** |

### 15-4. What it connects to on the internet

| Destination | When |
|---|---|
| Vercel servers | Sign-in, uploads, management |
| npm registry (`registry.npmjs.org`, or the one in your npm settings) | Installing and updating Vercel CLI |
| nodejs.org | Automatic Node.js install |
| `8.8.8.8` (Google's public DNS address) | **Black-window menu only**: the internet check of `INSTALL.bat --classic` and the connection check in the `시작하기` self-diagnosis (ping) |

Vercel CLI usage statistics can be turned off ([section 9](#9-settings)). Data handling by Edge/Chrome, Vercel, npm and Node.js follows each company's policy.

### 15-5. Protections and their limits

| Protection | Limit |
|---|---|
| The internal server is reachable only at `127.0.0.1` (your computer) | It cannot stop malware already running under your account on the same PC |
| A new secret ticket each launch, address check, external resources blocked on the screen (CSP) | No outside security audit has been done |
| Risky folders are blocked | It cannot recognize a folder of private files kept somewhere not on the list |
| Secret file name check: `.env`, `*.pem`, `*.key`, `*.pfx`, `*.p12`, SSH private keys, `credentials.json`, `secrets.json`, service account key names, `.npmrc` holding a token | Names not on the list (e.g. `client_secret*.json`, `*.p8`, `*.jks`) and secrets **inside** files are not searched |
| Environment variable values are passed through standard input, not the command line | You must keep a downloaded `.env.local` safe yourself |

---

## 16. Files and documents

```text
Vercel-CLI_One-Click_Kit/
├─ 시작하기.bat          start here
├─ INSTALL.bat           install tab
├─ RUN.bat               manage tab, black-window menu
├─ UNINSTALL.bat         remove tab
├─ lib/
│  ├─ open_dashboard.ps1
│  ├─ dash_server.ps1
│  ├─ dashboard.html     the program screen (not a manual)
│  ├─ folder_rules.ps1
│  ├─ install_node.ps1
│  ├─ start.ps1
│  └─ classic.ps1
├─ docs/images/          screenshots used in this document
├─ tests/                automated tests (repository only, not in the ZIP)
├─ tools/                manual check, PDF and screenshot tools (repository only)
├─ README.md             Korean manual (primary)
├─ README.en.md          English manual
├─ 왕초보가이드.md       Korean walk-through
├─ GUIDE.en.md           English walk-through
├─ *.pdf                 PDFs of the four documents above
├─ LICENSE               Apache License 2.0 full text
├─ NOTICE                copyright and attribution
└─ .gitattributes, .gitignore   Git settings (repository only)
```

| Looking for | File |
|---|---|
| English walk-through | [GUIDE.en.md](GUIDE.en.md) |
| Korean walk-through | [왕초보가이드.md](왕초보가이드.md) |
| License | [LICENSE](LICENSE), [NOTICE](NOTICE) |
| Read as PDF | [README.en.pdf](README.en.pdf), [GUIDE.en.pdf](GUIDE.en.pdf), [README.pdf](README.pdf), [왕초보가이드.pdf](왕초보가이드.pdf) |
| How to test (developers) | [tests/README.md in the repository](https://github.com/sodam-ai/Vercel-CLI_One-Click_Kit/blob/main/tests/README.md) (Korean) |

---

## 17. Problems and errors

| Symptom | What to do |
|---|---|
| Blue SmartScreen warning | **More info → Run anyway** |
| Nothing happens on double-click, a black window flashes and disappears, or you see "압축을 먼저 풀어 주세요" (extract first) | Right-click the ZIP → **Extract All** → run again from the new folder. Right-click the file → Properties → **Unblock** |
| A black menu appears instead of the dashboard | This is the normal fallback. Check that Edge or Chrome is installed |
| "키트와 연결이 끊겼어요" (connection lost) | Close the window and double-click the `bat` file again |
| "Node.js가 없어요 / 오래됐어요" (missing or too old) | 「설치」 tab → **자동으로 설치**, or get LTS from <https://nodejs.org/> |
| Install keeps failing | Check the internet. On a company PC ask your administrator about firewall or proxy |
| `vercel` not found | Press **새로고침** (refresh) at the top right; if still failing, close and run again |
| Sign-in not detected | 「시작」 tab → **로그인** again, or **내 계정 확인** |
| "팀이 여러 개예요" (several teams) | 「관리」 tab → accounts and teams: switch team once, then retry |
| "이미 연결된 폴더예요" (already linked) | Just upload. To link to another site, first move any `env-backup-…` files out of `.vercel`, delete the `.vercel` folder, then **change the site name** and upload (with the same name it links to the same site again) |
| "빌드에 실패했어요" (build failed) | The **first `Error` line** in the job log is the cause |
| A folder cannot be chosen | See [10-3](#10-3-folders-that-cannot-be-uploaded-and-secret-files); move the site into its own folder |
| Error saying a file cannot be written | Close other programs that have the folder open |
| Domain added but the site does not open | Check that you entered the DNS instructions shown on adding at the company where you bought the domain ([10-6](#10-6-domains-your-own-address)) |
| You stopped an upload but a deployment appeared | What was already sent can keep building on Vercel. Check 「배포 목록」, then roll back or delete |
| Secret file warning keeps appearing | Save `.vercelignore` as UTF-8 with one file name per line ([section 9](#9-settings)). If there is even one line starting with `!`, the kit does not trust the exclusion rules and the warning stays |
| Error about the team name ("팀 이름") | Type the English name exactly as 「팀 목록」 shows it |

**Only if you have confirmed that antivirus blocks the install**, how to pause it briefly: Start → **Windows Security** → **Virus & threat protection** → **Manage settings** → turn **Real-time protection** off → install → **turn it back on**. Your computer is less protected while it is off; on a company PC ask the administrator instead.

---

## 18. Frequently asked questions

**Q. Does it cost money?**
A. The kit, Node.js and Vercel CLI are free. The Vercel **service** depends on your plan ([section 4](#4-required-programs-and-download-addresses)).

**Q. Can I use it on a Mac or phone?**
A. No. Windows only.

**Q. Will it delete my files?**
A. The kit does not delete your website files. The 「삭제」 (delete) buttons on the 「관리」 tab remove deployments, projects, environment variables and domains on Vercel. 「내 PC로 받기」 (download to your PC) replaces `.env.local` with new values; **in the dashboard** the old file is backed up into `.vercel` (the black-window menu makes no backup).

**Q. Do I type a password into the kit?**
A. No. You sign in in the browser.

**Q. Do I have to put my code on GitHub?**
A. No. The files in the chosen folder are uploaded straight to Vercel. A GitHub account is not required either.

**Q. What kind of website can I upload?**
A. A set of files with `index.html`, or a project of a framework Vercel supports. Vercel decides how to build it. If it fails, see 「빌드 기록」 (build log).

**Q. Can I use it without internet?**
A. No. Installing, signing in and uploading all need it.

**Q. May the folder holding the kit have Korean letters or spaces in its name?**
A. Yes. A test that runs the `bat` files from a folder with Korean letters, spaces and brackets passes. The **site name**, however, must be in English letters and is filled in for you.

**Q. Does closing the window cut off an upload?**
A. An upload or install is finished first, then the kit exits.

**Q. Can others see my first upload?**
A. Yes. Anyone who knows the address can.

**Q. How do I remove an uploaded site?**
A. Picking an address under 「관리」 → 배포 목록 and pressing **삭제** removes **that one** deployment only; the addresses of other deployments stay open. To remove the whole site, delete the project in the project settings on vercel.com (deployments, domains and environment variables go with it, and this cannot be undone).

**Q. May I use it for work?**
A. The kit is Apache-2.0, so commercial use is allowed. But Vercel's **free plan is non-commercial only** ([section 22](#22-license-copyright-and-commercial-use)).

---

## 19. Update and uninstall

### Update

| What | How |
|---|---|
| Vercel CLI | 「설치」 tab → **최신 버전으로 업데이트** (black menu: `RUN.bat --classic` → `11`) |
| The kit | Download it again as in [section 5](#5-how-to-download-the-kit) and overwrite. With Git, run `git pull` in the kit folder |

Records such as the last folder live in `%LOCALAPPDATA%\Vercel-OneClick-Kit` and survive a fresh download.

### Uninstall

1. Double-click `UNINSTALL.bat` (or use the 「제거」 tab).
2. Removing **signs you out** whether the box is ticked or not. To delete the settings folder `%USERPROFILE%\.vercel` as well, tick **「로그인 정보도 지우기」** (also erase sign-in data). Sign-in files left behind because signing out failed are then erased too.
3. Press **제거하기** (remove) once.

**What stays:** your own files, Node.js, sites already uploaded, and the kit folder.

> **Black-window uninstall (`UNINSTALL.bat --classic`):** when it asks about the settings folders, they **are deleted unless you press `N` within 5 seconds.**

**For a full clean-up (optional):** delete the kit folder, `%LOCALAPPDATA%\Vercel-OneClick-Kit` the automatically installed `%LOCALAPPDATA%\Programs\node-portable` and, if present, the Vercel CLI settings folder `%APPDATA%\com.vercel.cli`, then remove the `node-portable` entry from your user `Path` under Windows "Edit environment variables for your account".

---

## 20. Change summary

Based on the Git history and published releases. Click a title to open it.

<details>
<summary><b>v3.0.2 — published 2026-12-28 (Korea time): safety checks and clearer notices (security)</b></summary>

- Running a `bat` file without extracting the ZIP now shows "압축을 먼저 풀어 주세요" (extract first) instead of closing at once.
- 「이 폴더 프로젝트에 추가」 (including adding a domain in the black-window menu) now attaches the domain **to the linked project**. Before, it was only registered on the account.
- When `.vercelignore` has a `!` line, `.env.local` is also warned about as a secret file.
- With more than 5 secret files you now see 「외 더 있어요」 (and more).
- The delete confirmation now says that typing a project name deletes the whole project (all deployments, domain links, environment variables and settings).
- The "already linked folder" notice now tells you to move the secret-value backups (`env-backup-…`) out first and to change the site name.
- Stopping an upload now tells you that Vercel may still be building it.
- Fixed: the kit could exit when the window was refreshed (F5) and the screen took long to come back.
- Corrected wrong advice messages for team switching and domain actions.
- Tightened input checks in the internal server (value type, request size limit).
- **If you uploaded with `v3.0.1` or older while `.vercelignore` had a `!` line:** on vercel.com open the project → **Deployments** → the deployment → **Source** and check whether `.env.local` is there. If it is, delete that deployment (**… → Delete**) and **replace** the keys or passwords it held.

</details>

<details>
<summary><b>v3.0.1 — published 2026-12-28 (Korea time): reading of `.vercelignore` fixed (security)</b></summary>

- `v3.0.0` wrongly treated files as excluded when `.vercelignore` was UTF-8 with BOM or UTF-16, or a rule had a leading space, a space after a slash, `**.pem`, brackets or `//`. Secret files could then be uploaded **without a warning**.
- **If you used `.vercelignore` and uploaded with `v3.0.0`:** on vercel.com open the project → **Deployments** → the deployment → **Source** and check whether a secret file is there. If it is, delete that deployment (**… → Delete**) and **replace** the keys or passwords it held.

</details>

<details>
<summary><b>v3.0.0 — published 2026-12-25 (Korea time): dashboard window and safety checks</b></summary>

- All four `bat` files open the dashboard window. The black menu stays available with `--classic`.
- Typed confirmation words were removed. Only things that cannot be undone ask once, with a button.
- Installation continues straight into sign-in.
- A first upload links a project under a non-clashing name before uploading.
- Risky folders are blocked, and secret files trigger one more question.
- **Behavior change:** network folders (NAS, shared folders, network drives) cannot be uploaded. Copy them to your PC first.
- Viewing runtime logs was fixed.
- If sign-out fails during removal you are told, and the sign-in data is erased directly when you chose that.
- The dashboard backs up the existing `.env.local` before downloading environment variables.
- Node.js 22 or newer is now the baseline.
- The manuals were rewritten with screenshots and flow charts.

</details>

<details>
<summary><b>v2.0.0 — published 2026-06-19 (UTC): Korean screens and license change</b></summary>

- Added the Korean entry file `시작하기.bat` and a PowerShell menu.
- Added automatic Node.js install without administrator rights.
- Reorganized the menu into two levels by category.
- Organized Korean and English manuals, beginner guides and PDFs.
- Changed the license from MIT to **Apache License 2.0** and added `NOTICE`.

</details>

<details>
<summary><b>v1.0.0 — 2026-04-25: first public version</b></summary>

- First release of `INSTALL.bat`, `RUN.bat`, `UNINSTALL.bat` and Korean/English READMEs.
- The license then was MIT. People who received that version keep their MIT rights.

</details>

---

## 21. Test, build and release

This section is for **developers and administrators who change the kit**. Everyday users can skip it.

### Build

There is **no build step.** The `bat`, `ps1` and `html` files run as they are. There is no `package.json`, database or server deployment setup.

### Automated tests

The tests are in the repository's `tests` folder (not in the downloaded ZIP). [Get the kit with Git](#5-how-to-download-the-kit), then run from the kit folder.

**Have ready:** Windows, Python 3, Node.js, Microsoft Edge, Playwright

```powershell
pip install playwright
python tests/run_all.py
```

**Good result:** one line starting with `OK` per test file and `all passed` as the last line. On failure the `FAIL` lines say why.

| Test file | What it checks |
|---|---|
| `test_rules` | Blocking risky folders, finding secret files |
| `test_server` | Request checks and command execution of the internal server |
| `test_ui` | The dashboard screen (actually operated in Edge) |
| `test_classic` | The black-window menu (`classic.ps1`) |
| `test_bats`, `test_bats_names` | The four `bat` files (from a folder with Korean letters, spaces and brackets) |
| `test_node` | Automatic Node.js install (fake downloads, nothing installed) |
| `test_start` | The black-window start menu (`start.ps1`) |

The real Vercel and npm are not called; fake programs are used. Only `test_node` reads the version list from nodejs.org. `test_rules` creates a virtual drive and `test_node` a temporary registry key for a moment and removes them. The `tests/sandbox` folder left afterwards can be deleted.

### Checking by hand

1. Syntax check (run in PowerShell from the kit folder; every line should show `0`):

```powershell
Get-ChildItem lib\*.ps1 | ForEach-Object { $e = $null; [void][System.Management.Automation.Language.Parser]::ParseFile($_.FullName, [ref]$null, [ref]$e); '{0}: {1}' -f $_.Name, $e.Count }
```

2. Press through by hand: each of the four `bat` files opens on the right tab, and `--classic` opens the black menu.
3. In the folder picker, the whole Desktop is refused, and a folder with `.env` shows the warning.

> Running a real `vercel` command from an automated test while signed out can open the sign-in page by itself. Use a test account or a fake CLI.

### File format rules (keep them when editing)

| File | Encoding | Line endings |
|---|---|---|
| `*.bat` | CP949 | CRLF |
| `lib\*.ps1` (except `dash_server.ps1`) | UTF-8 (BOM) | CRLF |
| `lib\dash_server.ps1` | ASCII only | CRLF |
| `lib\dashboard.html` | UTF-8 (no BOM) | LF |

### Manual tools

| Command (from the kit folder) | What it does | Needs |
|---|---|---|
| `python tools/check.py .` | Checks links, contents lists, diagram structure and outside addresses of the four manuals | Internet |
| `python tools/render.py .` | Rebuilds the four manuals as PDF | pandoc, Playwright, Edge, internet (downloads a pinned mermaid version and checks its fingerprint) |
| `python tools/shots.py .` | Retakes the screenshots in `docs/images` with example data | Playwright, Edge |

### Release (how the kit is published)

There is no server to deploy to. The GitHub repository and its Releases are the distribution point. Change on a working branch, merge into `main` through a Pull Request, then tag and create a Release. Because of the `.gitattributes` settings, the Source code (zip) of a Release leaves out `tests`, `tools`, `.gitignore` and `.gitattributes`.

---

## 22. License, copyright and commercial use

> The following is **for reference only** and is not legal advice. No legal effect is guaranteed and you use it at your own responsibility. For important decisions (commercial distribution, trademark use and so on) **consult a lawyer**. If any explanation here differs from the [LICENSE](LICENSE) text, **the LICENSE text prevails**.

### 22-1. License of this kit

| Item | Detail |
|---|---|
| Official name | **Apache License, Version 2.0** ([full text](https://www.apache.org/licenses/LICENSE-2.0)) |
| SPDX identifier | `Apache-2.0` |
| Copyright holder | **Copyright 2026 SoDam AI Studio** |
| Covers | Code (including the test and manual tools), manuals and PDFs and screenshots made for this repository |
| Does not cover | External programs the kit installs, and third-party trademarks and logos |

| You may | You must |
|---|---|
| Use, copy, modify, fork | Include a copy of `LICENSE` when you distribute |
| Redistribute, sell, use commercially | Keep the notices in `NOTICE` |
| Include it in your product | Mark the files you changed |
| Receive a patent license from contributors | Keep existing copyright, patent and trademark notices. That patent license ends if you start patent litigation |

- You are **not required to publish** your modified source.
- The license **grants no right to use trademarks.**
- It is provided **AS IS without warranty**, and liability is limited as the license states (sections 7 and 8).

### 22-2. External programs

The kit does **not bundle or redistribute** the programs below; your computer downloads them from their official sources. Each has its own license and terms.

| Program | Rights holder | License | Address |
|---|---|---|---|
| Vercel CLI | Vercel, Inc. | Apache-2.0 | <https://github.com/vercel/vercel> |
| Node.js | OpenJS Foundation and contributors | MIT (bundled parts have their own) | <https://github.com/nodejs/node/blob/main/LICENSE> |
| npm CLI | npm, Inc. and contributors | Artistic License 2.0 | <https://github.com/npm/cli> |
| Edge / Chrome / PowerShell | Microsoft / Google | Each company's terms | What is already on your PC is used |

**Tools used only for development** (not bundled in the repository): Python (PSF License), Playwright (Apache-2.0), pandoc (GPL-2.0 or later), mermaid (MIT).

The repository contains no font files, audio, video, AI models or outside images. The PDFs do, however, contain parts of the Windows fonts used to make them (Malgun Gothic, Segoe UI, Consolas, Trebuchet MS) so that they display correctly. Microsoft's [font redistribution FAQ](https://learn.microsoft.com/typography/fonts/font-faq#document-embedding) says the font files may not be redistributed, but documents made by programs that respect a font's embedding setting may include them. Do not take the fonts out of the PDFs to use them separately. The icon on screen is a shape drawn for this kit, and the pictures in the manuals are screenshots of this kit with example data. Some code and documents here were written with the help of AI tools. How far copyright protection applies to AI-made parts **needs confirmation**.

### 22-3. Commercial use: keep two things apart

| What | Commercial use |
|---|---|
| **Code and documents of this kit** | Allowed (follow the Apache-2.0 conditions) |
| **The Vercel service** (running your site) | The free Hobby plan is for **personal, non-commercial use only**. From the [terms](https://vercel.com/legal/terms): "You shall only use the Services under a Hobby plan for your personal or non-commercial use." Commercial use needs a paid plan |

A detailed definition of where "commercial use" begins was not found in the terms or the fair use guidelines checked on 2026-12-28 (**needs confirmation**). If it is unclear, for example with ad revenue, sales or work use, ask Vercel before uploading.

### 22-4. Trademarks

Vercel, the Vercel design, Next.js and related marks, designs and logos are trademarks or registered trademarks of Vercel, Inc. or its affiliates in the US and other countries. Node.js is a trademark of the OpenJS Foundation. Windows and Edge are trademarks of Microsoft; Chrome is a trademark of Google.

**About the name (needs confirmation, expert review needed):** the [Vercel brand guidelines](https://vercel.com/geist/brands) give **using a Vercel mark in the name of your own product, service or application** as an example of misuse, and require prior written permission for uses outside what they allow (checked 2026-12-28). The name of this kit contains "Vercel". It is there to say which service the tool is for and does not mean approval by or affiliation with Vercel, but whether this use is allowed under the guidelines **is not settled**. An open-source license grants no right to use trademarks. Before you modify and distribute or sell this kit, reconsider the name and the description.

### 22-5. Personal data and what you upload

- The kit's author collects no information about you.
- What goes to Vercel is handled under the [Vercel privacy policy](https://vercel.com/legal/privacy-policy).
- **The person who uploads is responsible for the content.** Do not upload other people's works, likeness or personal data without permission. If your site collects visitor data, follow the privacy law that applies (for example Korea's Personal Information Protection Act, or the EU's GDPR).
