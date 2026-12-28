# Vercel CLI One-Click Kit (Vercel 원클릭 키트)

[한국어 (primary)](README.md) · **English**

A Windows helper that lets you put your website on the internet (deploy it) and manage it with **buttons** instead of typed commands. Double-click `시작하기.bat` and a dashboard window opens.

> This kit is an **unofficial tool** made by SoDam AI Studio. It is not a product of Vercel, Inc., and is not approved, endorsed or sponsored by Vercel.

![Dashboard start screen. Status chips for Node.js, Vercel and sign-in at the top, then "do this now", the folder to upload, upload to the internet, and the Vercel account.](docs/images/dashboard-start.png)

*The folder name and version numbers on screen are examples. The screens are in Korean; this document shows each button as it appears, followed by its meaning.*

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

> **Do the diagrams show up as code?** The charts in sections 13–15 use a format called `mermaid`. The GitHub repository page draws them as pictures; a program such as Notepad shows the code. In that case open the file on GitHub, or read the **step table** right under each chart, which says the same thing.

---

## 1. About the project

| Word | Plain meaning |
|---|---|
| **Deploy** | Putting the website on your computer onto the internet so others can see it |
| **Vercel** | An online service that does that (company: Vercel, Inc.) |
| **Vercel CLI** | The official program that controls Vercel with typed commands |
| **Node.js** | The base program Vercel CLI needs in order to run |
| **This kit** | A helper that installs and uses the above through Korean buttons |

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

**Price of the Vercel service:** a free program (CLI) is not the same as a free **service**. Under Vercel's terms the free Hobby plan is for **personal or non-commercial use only**. Commercial use needs a paid plan. Prices can change; see <https://vercel.com/pricing> and <https://vercel.com/legal/terms>.

---

## 5. How to download the kit

### Way A. ZIP file (recommended for first-timers)

1. Open <https://github.com/sodam-ai/Vercel-CLI_One-Click_Kit>.
2. Press the green **Code** button → **Download ZIP**.
3. Right-click the file → **Extract All**. For example to `C:\Users\yourname\Vercel-Kit`.
4. It is fine if you see `시작하기.bat` in the folder.

> Double-clicking inside the ZIP **without extracting** does not work.
>
> **You can also use the Releases page:** download **Source code (zip)** from the [latest release](https://github.com/sodam-ai/Vercel-CLI_One-Click_Kit/releases/latest). The dashboard window in this document is included from `v3.0.0`; older versions do not have it.

### Way B. Git (for developers)

In PowerShell, go to where you want it and run:

```powershell
git clone https://github.com/sodam-ai/Vercel-CLI_One-Click_Kit.git
```

---

## 6. Quick start

| Step | Do this | You should see |
|---|---|---|
| **1** | Double-click `시작하기.bat` | A black window flashes, then the dashboard window opens |
| **2** | **「설치하기」** (set up) in the blue box → allow sign-in in the browser | `Node.js …`, `Vercel …`, `로그인됨` (signed in) with green dots at the top |
| **3** | **「폴더 고르기」** (pick folder) → **「처음 올리기」** (first upload) | 「올리기가 끝났어요」 (upload finished) and a **사이트 열기** (open site) button |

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
| 1 | 「설치」 (install) tab, step 1 | **자동으로 설치** (install automatically; enabled only if Node.js is missing or too old) | "Node.js … 설치 완료" (installed) | Use 「직접 받으러 가기」 (get it myself), install **LTS**, close the window and run again |
| 2 | 「설치」 tab, step 2 | **설치하기** (set up) | "잘 됐어요" (done) after 1–5 minutes | Check the internet; see [section 17](#17-problems-and-errors) |
| 3 | 「시작」 (start) tab | **로그인** (sign in) | "로그인됐어요" (signed in) after allowing in the browser | **로그인 페이지 열기** (open sign-in page) in the job window |

The **「설치하기」** button in the blue box of `시작하기.bat` runs 1→2→3 in a row. Opening `INSTALL.bat` starts it without a click.

**If an old Node.js (below 22) is already installed system-wide**, the automatic install does not replace it. Install LTS from <https://nodejs.org/>.

**Where things are installed**

| What | Where |
|---|---|
| Automatically installed Node.js | `%LOCALAPPDATA%\Programs\node-portable` |
| Vercel CLI | usually `%APPDATA%\npm` |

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

### Black-window menu (optional)

For those who prefer the old style, or if the dashboard does not open. Right-click an empty spot in the kit folder → **Open in Terminal** → type this and press Enter.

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

**Turning off Vercel CLI usage statistics (optional):** Vercel CLI sends usage statistics (telemetry) to Vercel by default. To stop that, after Vercel is installed run this in PowerShell ([official page](https://vercel.com/docs/cli/about-telemetry)):

```powershell
vercel telemetry disable
```

---

## 10. How to use it

### 10-1. Everyday user: first upload

1. Double-click `시작하기.bat`.
2. Under 「1. 올릴 폴더」 (folder to upload) press **폴더 고르기** and choose your website folder.
   - **Good:** the file names inside are listed in small labels. Check that nothing private is there.
   - **Red notice:** this folder cannot be uploaded ([see below](#10-3-folders-that-cannot-be-uploaded-and-secret-files)).
3. Under 「2. 인터넷에 올리기」 (upload to the internet) leave the **site name** as it is and press **처음 올리기**.
4. The job window shows progress. Wait until it ends.
   - **Good:** "올리기가 끝났어요" with **사이트 열기** (open site) and **주소 복사** (copy address).

### 10-2. Everyday user: uploading again after changes

| Button | Result | When |
|---|---|---|
| **미리보기로 올리기** (preview) | A temporary address; the live site stays | To check first (recommended) |
| **진짜 공개로 올리기** (go live) | Visitors see the change at once | After you have checked |

If something went wrong: 「관리」 tab → **배포 목록** (deployment list) → click the address to go back to → **이 버전으로 되돌리기** (roll back to this version).

### 10-3. Folders that cannot be uploaded, and secret files

**Blocked folders** (so your files are not published by mistake): the kit folder; the **whole** Desktop, Documents, Downloads, Pictures, Videos, Music or user folder; a whole drive; Windows and program folders; places holding sign-in data (`AppData`, dot folders such as `.ssh`); folders whose parent is linked to Vercel as a repository; network folders (NAS, shared folders, network drives); shortcut (junction) folders or virtual drives whose real location cannot be found out. A website folder **inside** Desktop or Documents can be chosen.

**Secret file check:** if the folder or its subfolders contain files such as `.env`, `.pem` or private keys, you are asked once more before uploading. You are also told and asked when the check could not be finished, because there are very many files and folders (more than about 20,000) or some folder cannot be read.

![Secret file confirmation: two file names with 취소 (cancel) and 그래도 올리기 (upload anyway) buttons.](docs/images/dashboard-secret-confirm.png)

It searches by file **name**, so it cannot catch every secret. Passwords written inside your code are yours to check. Vercel does not upload `.env.local` in the first place.

### 10-4. Administrator: the 「관리」 tab

![Manage tab: deployments, environment variables, domains, project, accounts and teams.](docs/images/dashboard-manage.png)

1. Press **배포 목록** and address buttons appear under the result. Click one to fill the 「배포 주소」 (deployment address) box.
2. Then press **상세 정보** (details) / **빌드 기록** (build log) / **실행 기록** (runtime log) / **다시 올리기** (redeploy) / **공개로 승격** (promote) / **이 버전으로 되돌리기** (roll back) / **삭제** (delete).
3. The **runtime log** covers the last 30 minutes and works only when the chosen folder is **linked** to a Vercel project.
4. If you put a **project name** instead of an address in the delete box, **every deployment** of that project is deleted.

### 10-5. When does it ask again?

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

You never type these. The table shows which command each button runs for you. (The dashboard adds `--no-color` to all of them.)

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
| Env add / delete | `vercel env add <name> --environment <env> --yes` / `vercel env rm <name> --environment <env> --confirm-name <name>` |
| Domain list / add / delete | `vercel domains ls` / `vercel domains add <domain>` / `vercel domains rm <domain> --confirm-name <domain>` |
| DNS records | `vercel dns ls <domain>` |
| Link project / download settings | `vercel link --yes --project <name>` / `vercel pull --yes` |
| Run locally / new project | `vercel dev` / `vercel init` (new black window) |
| Team list / switch | `vercel teams ls` / `vercel switch <team>` |
| Remove | `vercel logout` then `npm uninstall -g vercel --no-fund --no-audit` |

Parts in angle brackets like `<address>` are replaced with real values. If a team is selected, `--scope <team>` is added to the link command.

### Black-window menu (`RUN.bat --classic`)

`1`–`4` common actions · `5`–`10` groups · `11` update · `0` exit. In this menu you answer Vercel CLI's own questions.

---

## 13. Workflow

The order from first install to going live.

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
| Black-window menu | `RUN.bat`, `lib\start.ps1`, `lib\classic.ps1` | The same work as a text menu | CLI |

---

## 15. Security and data flow

### 15-1. When you press upload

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
| Reads | **Whether** that sign-in file holds a token, the selected team name, file names in the chosen folder and its Vercel link data (`.vercel`), `.vercelignore` |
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
| Secret file name check | Secrets inside file contents are not searched |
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
├─ README.md             Korean manual (primary)
├─ README.en.md          English manual
├─ 왕초보가이드.md       Korean walk-through
├─ GUIDE.en.md           English walk-through
├─ *.pdf                 PDFs of the four documents above
├─ LICENSE               Apache License 2.0 full text
├─ NOTICE                copyright and attribution
└─ .gitattributes, .gitignore
```

| Looking for | File |
|---|---|
| English walk-through | [GUIDE.en.md](GUIDE.en.md) |
| Korean walk-through | [왕초보가이드.md](왕초보가이드.md) |
| License | [LICENSE](LICENSE), [NOTICE](NOTICE) |

---

## 17. Problems and errors

| Symptom | What to do |
|---|---|
| Blue SmartScreen warning | **More info → Run anyway** |
| Nothing happens on double-click | Check that the ZIP was **extracted**. Right-click the file → Properties → **Unblock** |
| A black menu appears instead of the dashboard | This is the normal fallback. Check that Edge or Chrome is installed |
| "키트와 연결이 끊겼어요" (connection lost) | Close the window and double-click the `bat` file again |
| "Node.js가 없어요 / 오래됐어요" (missing or too old) | 「설치」 tab → **자동으로 설치**, or get LTS from <https://nodejs.org/> |
| Install keeps failing | Check the internet. On a company PC ask your administrator about firewall or proxy |
| `vercel` not found | Press **새로고침** (refresh) at the top right; if still failing, close and run again |
| Sign-in not detected | 「시작」 tab → **로그인** again, or **내 계정 확인** |
| "팀이 여러 개예요" (several teams) | 「관리」 tab → accounts and teams: switch team once, then retry |
| "이미 연결된 폴더예요" (already linked) | Just upload. To link to another site, delete the folder's `.vercel` folder first |
| "빌드에 실패했어요" (build failed) | The **first `Error` line** in the job log is the cause |
| A folder cannot be chosen | See [10-3](#10-3-folders-that-cannot-be-uploaded-and-secret-files); move the site into its own folder |
| Error saying a file cannot be written | Close other programs that have the folder open |

**Only if you have confirmed that antivirus blocks the install**, how to pause it briefly: Start → **Windows Security** → **Virus & threat protection** → **Manage settings** → turn **Real-time protection** off → install → **turn it back on**. Your computer is less protected while it is off; on a company PC ask the administrator instead.

---

## 18. Frequently asked questions

**Q. Does it cost money?**
A. The kit, Node.js and Vercel CLI are free. The Vercel **service** depends on your plan ([section 4](#4-required-programs-and-download-addresses)).

**Q. Can I use it on a Mac or phone?**
A. No. Windows only.

**Q. Will it delete my files?**
A. The kit does not delete your website files. The delete button removes a deployment on Vercel. Downloading environment variables replaces `.env.local` with new values and backs up the old file into `.vercel`.

**Q. Do I type a password into the kit?**
A. No. You sign in in the browser.

**Q. Does closing the window cut off an upload?**
A. An upload or install is finished first, then the kit exits.

**Q. Can others see my first upload?**
A. Yes. Anyone who knows the address can.

**Q. How do I remove an uploaded site?**
A. 「관리」 → 배포 목록 → **삭제**, or the project settings on vercel.com.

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
2. To erase the sign-in data as well, tick **「로그인 정보도 지우기」**. This also deletes the settings folder `%USERPROFILE%\.vercel`.
3. Press **제거하기** (remove) once.

**What stays:** your own files, Node.js, sites already uploaded, and the kit folder.

> **Black-window uninstall (`UNINSTALL.bat --classic`):** when it asks about the settings folders, they **are deleted unless you press `N` within 5 seconds.**

**For a full clean-up (optional):** delete the kit folder, `%LOCALAPPDATA%\Vercel-OneClick-Kit` and the automatically installed `%LOCALAPPDATA%\Programs\node-portable`, then remove the `node-portable` entry from your user `Path` under Windows "Edit environment variables for your account".

---

## 20. Change summary

Based on the Git history and published releases. Click a title to open it.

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

### Test

The repository **does not include an automated test suite.** Check at least the following.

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

### Release (how the kit is published)

There is no server to deploy to. The GitHub repository is the distribution point. Change on a working branch, then merge into `main` through a Pull Request. The PDFs are made from the Markdown documents; the conversion script is not in the repository.

---

## 22. License, copyright and commercial use

> The following is **for reference only** and is not legal advice. No legal effect is guaranteed and you use it at your own responsibility. For important decisions (commercial distribution, trademark use and so on) **consult a lawyer**. If any explanation here differs from the [LICENSE](LICENSE) text, **the LICENSE text prevails**.

### 22-1. License of this kit

| Item | Detail |
|---|---|
| Official name | **Apache License, Version 2.0** ([full text](https://www.apache.org/licenses/LICENSE-2.0)) |
| SPDX identifier | `Apache-2.0` |
| Copyright holder | **Copyright 2026 SoDam AI Studio** |
| Covers | Code, manuals and PDFs and screenshots made for this repository |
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

The repository contains no fonts, audio, video, AI models or outside images. The icon on screen is a shape drawn for this kit, and the pictures in the manuals are screenshots of this kit with example data. Some code and documents here were written with the help of AI tools. How far copyright protection applies to AI-made parts **needs confirmation**.

### 22-3. Commercial use: keep two things apart

| What | Commercial use |
|---|---|
| **Code and documents of this kit** | Allowed (follow the Apache-2.0 conditions) |
| **The Vercel service** (running your site) | The free Hobby plan is for **personal, non-commercial use only**. From the [terms](https://vercel.com/legal/terms): "You shall only use the Services under a Hobby plan for your personal or non-commercial use." Commercial use needs a paid plan |

### 22-4. Trademarks

Vercel, the Vercel design, Next.js and related marks, designs and logos are trademarks or registered trademarks of Vercel, Inc. or its affiliates in the US and other countries. Node.js is a trademark of the OpenJS Foundation. Windows and Edge are trademarks of Microsoft; Chrome is a trademark of Google.

"Vercel" in the name of this kit **describes which service the tool is for**; it does not mean approval by or affiliation with Vercel. Before you modify and distribute or sell this kit, read the [Vercel brand guidelines](https://vercel.com/geist/brands).

### 22-5. Personal data and what you upload

- The kit's author collects no information about you.
- What goes to Vercel is handled under the [Vercel privacy policy](https://vercel.com/legal/privacy-policy).
- **The person who uploads is responsible for the content.** Do not upload other people's works, likeness or personal data without permission. If your site collects visitor data, follow the privacy law that applies (for example Korea's Personal Information Protection Act, or the EU's GDPR).
