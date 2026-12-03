# CODE-SCOPE — All-in-One Project Intelligence

**CODE-SCOPE** is a fast, lightweight, self-hosted web application that inspects any **`.zip` project archive** or **public GitHub repository URL** and generates a complete architectural, metric, security, and authorship report in seconds.

## Key Features

- **Dual Input Modes:** Drag-and-drop `.zip` archive upload (up to 150 MB with Zip-Slip & Zip-Bomb protection) or direct public GitHub repository URL scanning.
- **Structure & LOC Metrics:** Counts folders, ignored build/vendor directories (`node_modules`, `venv`, `bin`, `obj`), source code files, code lines, comments, and blank lines.
- **Tech Stack & Dependencies:** Language breakdown with interactive Chart.js visualization, framework/database detection (ASP.NET Core, Django, FastAPI, React, Angular, SQL Server, PostgreSQL, Gemini/Groq AI, Docker, etc.), and exact package versions from `package.json`, `requirements.txt`, and `.csproj`.
- **Architecture Signals:** Detects API endpoints/controllers, database models/tables, and classifies the project type.
- **AI vs. Human Authorship Estimator:** Multi-signal heuristic analysis (structure uniformity, pattern duplication, comment density, naming consistency).
- **Security & Project Health:** Scans for exposed API keys/secrets, checks for `README.md`, `LICENSE`, automated tests, and CI/CD workflows, and assigns an overall Quality Score (`0–100`, Grade `A+` to `D`).
- **Client-Ready Exports:** One-click **Save PDF Report** and **Export JSON**.

## Quick Start

```bash
git clone https://github.com/syedmuhammadsaim/CODE-SCOPE.git
cd CODE-SCOPE
pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8050
```

Open `http://127.0.0.1:8050` in your browser (or double-click `start.bat` on Windows).

## Author

**Syed Muhammad Saim** — [GitHub](https://github.com/syedmuhammadsaim)
