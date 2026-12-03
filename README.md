<div align="center">

  <img src="static/logo.svg" alt="CODE-SCOPE Logo" width="120" height="120" />

  <br />

  # 🔍 CODE-SCOPE — All-in-One Project Intelligence
  ### *Instant Static Analysis, Architecture Discovery, Tech Stack Profiling & AI-Code Detection*

  <br />

  <p align="center">
    Drop any <b><code>.zip</code> project archive</b> or paste any <b>public GitHub repository URL</b> to inspect folders, files, lines of code, frameworks, dependencies, API routes, security secrets, and AI-vs-human authorship signals in seconds.
  </p>

  <br />

  <!-- REPO & STATUS BADGES -->
  <p align="center">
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

</div>

<br />

---

<a id="features"></a>
## ✨ All-in-One Intelligence Capabilities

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

<a id="architecture"></a>
## 🏗️ System Architecture & API Endpoints

| Endpoint / File | Method | Responsibility |
| :--- | :---: | :--- |
| `/` | `GET` | Serves the responsive Warm Alabaster & Charcoal Ink dashboard ([index.html](templates/index.html)). |
| `/api/analyze` | `POST` | Safely extracts an uploaded `.zip` in an isolated temp folder (Zip-Slip & Zip-Bomb guarded) and returns full JSON metrics. |
| `/api/analyze-github` | `POST` | Shallow-clones (`--depth 1`) any public GitHub repository into a temp directory, runs full analysis, and cleans up immediately. |
| `/static/logo.svg` | `GET` | Serves the custom CODE-SCOPE vector brand mark and favicon. |

<br />

---

<a id="ai-detection"></a>
## 🧠 How AI vs. Human Authorship Estimation Works

CODE-SCOPE computes four transparent structural signals across all eligible source code files (`analyzer.py`):

1. **Structure Uniformity:** Measures coefficient of variation across file LOC lengths.
2. **Pattern Duplication:** Uses SHA-256 file hashing to identify repeated boilerplate or duplicated modules.
3. **Comment / Doc Density:** Evaluates comment-to-code line ratios across source files.
4. **Naming Consistency:** Tracks standardized naming conventions across the codebase.

> **Note:** Authorship metrics are structural heuristic indicators intended for engineering review and portfolio auditing, not cryptographic proof.

<br />

---

<a id="quick-start"></a>
## 🚀 Quick Start & Installation

### 📋 Prerequisites
* **Python 3.10+**
* **Git** (required for scanning remote GitHub URLs)

### 1. Clone the Repository
```bash
git clone https://github.com/syedmuhammadsaim/CODE-SCOPE.git
cd CODE-SCOPE
```

### 2. Install Dependencies
```bash
python -m pip install -r requirements.txt
```

### 3. Run the Web Application
```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8050
```
*(On Windows, you can also double-click **`start.bat`** to launch the server and open your browser automatically.)*

Open **`http://127.0.0.1:8050`** in your browser!

<br />

---

<a id="structure"></a>
## 📂 Complete Project Structure

```text
CODE-SCOPE/
├── app.py                  # FastAPI backend server (/ , /api/analyze , /api/analyze-github)
├── analyzer.py             # Core static analysis, ZIP guard, LOC, dependency & AI heuristic engine
├── requirements.txt        # Python dependencies (FastAPI, Uvicorn, Jinja2, python-multipart)
├── start.bat               # One-click Windows launcher
├── .gitignore              # Git ignore rules
├── static/
│   └── logo.svg            # Custom CODE-SCOPE vector logo & favicon
└── templates/
    └── index.html          # Single-page dashboard UI with Chart.js & PDF print layout
```

<br />

---

<a id="author"></a>
## 👨‍💻 Author

**Syed Muhammad Saim**  
*Full Stack Developer · Enterprise Software Architect · AI Systems Engineer*

<p align="left">
  <a href="https://github.com/syedmuhammadsaim">
    <img src="https://img.shields.io/badge/GitHub-syedmuhammadsaim-1C1917?style=for-the-badge&logo=github&logoColor=white" alt="GitHub" />
  </a>
  &nbsp;
  <a href="https://linkedin.com/in/syed-muhammad-saim-a9ab47439" target="_blank">
    <img src="https://img.shields.io/badge/LinkedIn-Connect-0077B5?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" />
  </a>
  &nbsp;
  <a href="mailto:syedmuhammadsaim.contact@gmail.com">
    <img src="https://img.shields.io/badge/Email-Contact-9A3412?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" />
  </a>
</p>

---

<div align="center">
  <i>Engineered for instant, transparent codebase intelligence.</i>
</div>
