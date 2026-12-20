<div align="center">

  <img src="static/logo.svg" alt="CODE-SCOPE Logo" width="120" height="120" />

  <br />

  # 🔍 CODE-SCOPE — All-in-One Project Intelligence
  ### *Instant Static Analysis, Architecture Discovery, Tech Stack Profiling & AI-Code Detection*

  <br />

  <p align="center">
    🔗 <b>Live:</b> <a href="https://code-scope-production.up.railway.app">code-scope-production.up.railway.app</a>
  </p>

  <p align="center">
    Drop any <b><code>.zip</code> project archive</b> or paste any <b>public GitHub repository URL</b> to inspect folders, files, lines of code, frameworks, dependencies, API routes, security secrets, and AI-vs-human authorship signals in seconds.
  </p>

  <br />

  <!-- REPO & STATUS BADGES -->
  <p align="center">
    <a href="https://code-scope-production.up.railway.app">
      <img src="https://img.shields.io/badge/LIVE_DEMO-code--scope-15803D?style=for-the-badge&logo=railway&logoColor=white" alt="Live Demo" />
    </a>
    &nbsp;
    <a href="https://github.com/syedmuhammadsaim/CODE-SCOPE">
      <img src="https://img.shields.io/badge/GitHub-CODE--SCOPE-1C1917?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Repo" />
    </a>
    &nbsp;
    <img src="https://img.shields.io/badge/VERSION-2.0.0-9A3412?style=for-the-badge" alt="Version 2.0.0" />
    &nbsp;
    <img src="https://img.shields.io/badge/SECURITY-ZIP--SLIP_%26_BOMB_GUARD-15803D?style=for-the-badge" alt="Security Guarded" />
  </p>

  <!-- TECH STACK BADGES -->
  <p align="center">
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python_3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" /></a>
    &nbsp;
    <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" /></a>
    &nbsp;
    <a href="https://www.uvicorn.org/"><img src="https://img.shields.io/badge/Uvicorn-1C1917?style=for-the-badge&logo=gunicorn&logoColor=white" alt="Uvicorn" /></a>
    &nbsp;
    <a href="https://www.chartjs.org/"><img src="https://img.shields.io/badge/Chart.js-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white" alt="Chart.js" /></a>
    &nbsp;
    <a href="https://jinja.palletsprojects.com/"><img src="https://img.shields.io/badge/Jinja2-B41717?style=for-the-badge&logo=jinja&logoColor=white" alt="Jinja2" /></a>
  </p>

  <br />

  <!-- QUICK NAVIGATION LINKS -->
  <p align="center">
    <a href="#features"><b>✨ All-in-One Features</b></a> &nbsp;•&nbsp;
    <a href="#architecture"><b>🏗️ Architecture & API</b></a> &nbsp;•&nbsp;
    <a href="#ai-detection"><b>🧠 AI Code Estimator</b></a> &nbsp;•&nbsp;
    <a href="#quick-start"><b>🚀 Quick Start</b></a> &nbsp;•&nbsp;
    <a href="#structure"><b>📂 Project Structure</b></a> &nbsp;•&nbsp;
    <a href="#author"><b>👨‍💻 Author</b></a>
  </p>

  <br />

  <!-- LIVE WEBSITE PREVIEW -->
  <img src="docs/screenshots/code-scope-homepage.png" alt="CODE-SCOPE Live Website Preview — ZIP & GitHub Repository Analyzer" width="100%" style="border-radius: 8px; box-shadow: 0 4px 16px rgba(0,0,0,0.2);" />

  <br />

  <p align="center">
    <em>🌐 <b>CODE-SCOPE Live Platform</b> &nbsp;•&nbsp; Deployed on Railway &nbsp;•&nbsp; <a href="https://code-scope-production.up.railway.app" target="_blank"><b>code-scope-production.up.railway.app</b></a></em>
  </p>

</div>

<br />

---

<br />

<a id="features"></a>
## ✨ All-in-One Intelligence Capabilities

<br />


| Module | What CODE-SCOPE Analyzes & Reports |
| :--- | :--- |
| **📦 Dual Input Modes** | Upload any **`.zip` archive** (drag-and-drop, up to 150 MB) or paste any **public GitHub URL** (`https://github.com/user/repo` or `github.com/user/repo`). |
| **📁 Structure & LOC** | Exact **Total Folders**, **Total Files**, **Source Code Files**, **Code Lines**, **Comments**, and **Blank Lines** (automatically skips `node_modules`, `venv`, `bin`, `obj`, `.git`). |
| **🧩 Tech Stack & Packages** | Detects **35+ languages** with an interactive Chart.js donut chart, frameworks (ASP.NET Core, Django, FastAPI, React, Angular, Next.js, Docker, Gemini/Groq AI), and exact dependencies from `package.json`, `requirements.txt`, and `.csproj`. |
| **🔌 API & Database Signals** | Scans codebases to count **API Endpoints / Controllers** and **Database Models / Tables**, and auto-classifies project type. |
| **🧠 AI vs. Human Estimator** | Evaluates structure uniformity, pattern duplication, comment density, and naming consistency to estimate **AI-pattern % vs. Human-pattern %**. |
| **🛡️ Security & Health Audit** | Scans for hardcoded secrets (AWS keys, GitHub tokens, Google API keys, Stripe keys, private keys, DB connection strings), plus `README`, `License`, `Tests`, and `CI/CD` checks. |
| **📄 Client-Ready Exports** | Assigns an overall **Quality Score (`0–100`, Grade `A+` to `D`)** with one-click **Save PDF Report** and **Export JSON**. |

<br />

---

<br />

<a id="architecture"></a>
## 🏗️ System Architecture & API Endpoints

<br />


| Endpoint / File | Method | Responsibility |
| :--- | :---: | :--- |
| `/` | `GET` | Serves the responsive Warm Alabaster & Charcoal Ink dashboard ([index.html](templates/index.html)). |
| `/api/analyze` | `POST` | Safely extracts an uploaded `.zip` in an isolated temp folder (Zip-Slip & Zip-Bomb guarded) and returns full JSON metrics. |
| `/api/analyze-github` | `POST` | Fetches any public GitHub repository tree via the GitHub API and downloads source files in parallel (tarball fallback), runs full analysis, and cleans up immediately. |
| `/static/logo.svg` | `GET` | Serves the custom CODE-SCOPE vector brand mark and favicon. |
| `/sitemap.xml`, `/robots.txt` | `GET` | SEO files generated from the live origin (absolute URLs, real `lastmod`). |
| `/health` | `GET` | Lightweight uptime probe used by the hosting platform. |

<br />

---

<br />

<a id="ai-detection"></a>
## 🧠 How AI vs. Human Authorship Estimation Works

<br />


CODE-SCOPE computes four transparent structural signals across all eligible source code files (`analyzer.py`):

1. **Structure Uniformity:** Measures coefficient of variation across file LOC lengths.
2. **Pattern Duplication:** Uses SHA-256 file hashing to identify repeated boilerplate or duplicated modules.
3. **Comment / Doc Density:** Evaluates comment-to-code line ratios across source files.
4. **Naming Consistency:** Tracks standardized naming conventions across the codebase.

> **Note:** Authorship metrics are structural heuristic indicators intended for engineering review and portfolio auditing, not cryptographic proof.

<br />

---

<br />

<a id="quick-start"></a>
## 🚀 Quick Start & Installation

<br />


<br />

### 📋 Prerequisites

<br />

* **Python 3.10+**
* **Internet access** (required for scanning remote GitHub URLs)

<br />

### 1. Clone the Repository

<br />

```bash
git clone https://github.com/syedmuhammadsaim/CODE-SCOPE.git
cd CODE-SCOPE
```

<br />

### 2. Install Dependencies

<br />

```bash
python -m pip install -r requirements.txt
```

<br />

### 3. Run the Web Application

<br />

```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8050
```
*(On Windows, you can also double-click **`start.bat`** to launch the server and open your browser automatically.)*

Open **`http://127.0.0.1:8050`** in your browser!

<br />

---

<br />

<a id="structure"></a>
## 📂 Complete Project Structure

<br />


```text
CODE-SCOPE/
├── app.py                  # FastAPI backend server (/ , /api/analyze , /api/analyze-github)
├── analyzer.py             # Core static analysis, ZIP guard, LOC, dependency & AI heuristic engine
├── requirements.txt        # Python dependencies (FastAPI, Uvicorn, Jinja2, python-multipart, requests)
├── start.bat               # One-click Windows launcher
├── .gitignore              # Git ignore rules
├── static/
│   └── logo.svg            # Custom CODE-SCOPE vector logo & favicon
└── templates/
    └── index.html          # Single-page dashboard UI with Chart.js & PDF print layout
```

<br />

---

<br />

<a id="deploy"></a>
## 🌐 Free Deployment & SEO Setup

<br />


This repo ships a `render.yaml` Docker blueprint, so a free host can run it with zero config.

<br />

### 1. Deploy free (Render)

<br />

1. Open [render.com](https://render.com) → **New → Blueprint** → connect `syedmuhammadsaim/CODE-SCOPE`.
2. Render reads `render.yaml` (Docker, `plan: free`, health check `/health`) and deploys.
   Free instances sleep after ~15 minutes idle, so the first visit can take ~50 s to wake.
3. Your live URL will be `https://code-scope.onrender.com` (or whatever name you pick).

<br />

### 1b. Deploy free without a card (Railway)

<br />

Render asks for card verification for new accounts; Railway does not.

1. Open [railway.com](https://railway.com) → **Login with GitHub** → authorize.
2. **New Project** → **Deploy from GitHub repo** → pick `syedmuhammadsaim/CODE-SCOPE`.
3. Railway finds the `Dockerfile` and builds it automatically — no settings needed (the container listens on Railway's `PORT`).
4. Open the service → **Settings → Networking → Generate Domain** to get `https://<name>.up.railway.app`.
5. **Variables** → add `SITE_URL` = that domain → Redeploy.

Railway's 30-day trial gives $5 of credit with no card, then the Free plan gives $1/month of usage and services sleep after 5–10 idle minutes (they wake on the next request).

<br />

### 2. Environment variables (Dashboard → Environment)

<br />


| Key | Value | Why it matters |
| :--- | :--- | :--- |
| `SITE_URL` | `https://your-app.onrender.com` | Absolute URLs in canonical, `sitemap.xml`, `robots.txt` and Open Graph tags. If omitted, the request origin is used automatically. |
| `GOOGLE_SITE_VERIFICATION` | Search Console verification code | Injects `<meta name="google-site-verification">` so the property verifies without editing code. |
| `GROQ_API_KEY` | *(optional)* | Enables the AI review summary. |

<br />

### 3. Get indexed by Google

<br />

1. [Google Search Console](https://search.google.com/search-console) → **Add property** → **URL prefix** → paste the live URL → verify with the HTML tag code above.
2. **Sitemaps** → submit `https://your-app.onrender.com/sitemap.xml`.
3. **URL Inspection** → paste the homepage → **Request indexing** (usually live in 1–3 days).
4. Wait until Search Console → Indexing reports the URL as **URL is on Google**.

<br />

### 4. SEO already built into the app

<br />

- Rich `<title>`, meta description, keywords, canonical URL and `robots` with `max-image-preview:large`
- Open Graph + Twitter `summary_large_image` card with generated `static/og-image.jpg`
- Schema.org `SoftwareApplication` and `WebSite` JSON-LD
- Absolute `sitemap.xml` (with `lastmod`) and `robots.txt` generated from the live origin
- `/llms.txt` for AI crawlers and `/health` for uptime monitors

**Post-deploy checklist (free, high impact):** put the live URL in the GitHub repo's *Website* field and as the first README badge, add topics (`code-analysis`, `static-analysis`, `fastapi`, `developer-tools`, `loc-counter`), share it on Show HN / r/webdev / X, and link it from your portfolio — a new site ranks mostly on backlinks plus Search Console indexing.

<br />

---

<br />

<a id="author"></a>
## 👨‍💻 Author

<br />


<br />

**Syed Muhammad Saim**
* **🌐 Live Platform:** [https://code-scope-production.up.railway.app](https://code-scope-production.up.railway.app)
* **GitHub:** [@syedmuhammadsaim](https://github.com/syedmuhammadsaim)
* **Email:** syedmuhammadsaim.contact@gmail.com
* **Repository:** [syedmuhammadsaim/CODE-SCOPE](https://github.com/syedmuhammadsaim/CODE-SCOPE)
* **Status:** Verified Active Production Platform
* **Contributions:** Open to Pull Requests, Code Reviews & Community Discussions

<br />

---

<br />

<div align="center">
  <sub>Built with ❤️ for instant, transparent codebase intelligence, architecture discovery, and engineering quality.</sub>
</div>
