"""
CodeScope All-in-One Static Analysis Engine
Extracts and analyzes any project (ZIP archive or GitHub repository) to report:
- Project Type & Architecture Classification
- Overall Quality Score (0-100 & Letter Grade)
- Folder & File counts + Interactive Folder Tree
- Lines of Code (code, comments, blanks) per language
- Tech Stack, Frameworks & Exact Dependencies/Packages
- API Endpoints / Controllers & Database Models count
- AI-Generated vs Human-Written Code Estimator
- Security Secret Scan & Project Health Signals
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any

MAX_ZIP_FILES = 15_000
MAX_UNCOMPRESSED_BYTES = 350 * 1024 * 1024  # 350 MB zip-bomb guard
MAX_READ_FILE_BYTES = 2 * 1024 * 1024       # 2 MB per file

IGNORE_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "venv", ".venv", "env",
    "__pycache__", ".pytest_cache", ".mypy_cache", "dist", "build",
    "out", "bin", "obj", ".next", ".nuxt", ".svelte-kit", ".idea",
    ".vscode", "coverage", ".nyc_output", "vendor", "packages",
    "bower_components", ".gradle", "target", "Pods", "DerivedData",
}

LANGUAGE_BY_EXT: dict[str, str] = {
    ".py": "Python",
    ".cs": "C#",
    ".cshtml": "Razor",
    ".razor": "Razor",
    ".js": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".jsx": "JavaScript (JSX)",
    ".ts": "TypeScript",
    ".tsx": "TypeScript (TSX)",
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "Sass",
    ".less": "LESS",
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".go": "Go",
    ".rs": "Rust",
    ".php": "PHP",
    ".rb": "Ruby",
    ".swift": "Swift",
    ".dart": "Dart",
    ".c": "C",
    ".h": "C/C++ Header",
    ".cpp": "C++",
    ".hpp": "C++",
    ".cc": "C++",
    ".sql": "SQL",
    ".sh": "Shell",
    ".ps1": "PowerShell",
    ".vue": "Vue",
    ".svelte": "Svelte",
    ".json": "JSON",
    ".xml": "XML",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".md": "Markdown",
    ".toml": "TOML",
    ".csproj": "MSBuild (.csproj)",
    ".sln": "Visual Studio Solution",
    ".slnx": "Visual Studio Solution",
}

NON_CODE_LANGUAGES = {"JSON", "XML", "YAML", "Markdown", "TOML", "MSBuild (.csproj)", "Visual Studio Solution"}

LINE_COMMENT_PREFIXES: dict[str, tuple[str, ...]] = {
    "Python": ("#",),
    "Shell": ("#",),
    "PowerShell": ("#",),
    "Ruby": ("#",),
    "C#": ("//", "///"),
    "JavaScript": ("//",),
    "JavaScript (JSX)": ("//",),
    "TypeScript": ("//",),
    "TypeScript (TSX)": ("//",),
    "Java": ("//",),
    "Kotlin": ("//",),
    "Go": ("//",),
    "Rust": ("//",),
    "PHP": ("//", "#"),
    "Swift": ("//",),
    "Dart": ("//",),
    "C": ("//",),
    "C++": ("//",),
    "C/C++ Header": ("//",),
    "SQL": ("--",),
}

FRAMEWORK_SIGNATURES: dict[str, tuple[str, str]] = {
    "microsoft.aspnetcore": ("ASP.NET Core", "Backend"),
    "microsoft.entityframeworkcore": ("Entity Framework Core", "ORM / Database"),
    "questpdf": ("QuestPDF", "Reporting"),
    "django": ("Django", "Backend"),
    "djangorestframework": ("Django REST Framework", "API"),
    "fastapi": ("FastAPI", "Backend"),
    "flask": ("Flask", "Backend"),
    "uvicorn": ("Uvicorn", "Server"),
    "react": ("React", "Frontend"),
    "next": ("Next.js", "Full-Stack"),
    "@angular/core": ("Angular", "Frontend"),
    "vue": ("Vue.js", "Frontend"),
    "svelte": ("Svelte", "Frontend"),
    "tailwindcss": ("Tailwind CSS", "Styling"),
    "bootstrap": ("Bootstrap", "Styling"),
    "express": ("Express.js", "Backend"),
    "nestjs": ("NestJS", "Backend"),
    "spring-boot": ("Spring Boot", "Backend"),
    "laravel": ("Laravel", "Backend"),
    "flutter": ("Flutter", "Mobile"),
    "postgresql": ("PostgreSQL", "Database"),
    "psycopg": ("PostgreSQL", "Database"),
    "mysql": ("MySQL", "Database"),
    "mongodb": ("MongoDB", "Database"),
    "mongoose": ("MongoDB", "Database"),
    "redis": ("Redis", "Cache / DB"),
    "sqlite": ("SQLite", "Database"),
    "sqlserver": ("SQL Server", "Database"),
    "microsoft.data.sqlclient": ("SQL Server", "Database"),
    "firebase": ("Firebase", "Cloud / Auth"),
    "google.genai": ("Google Gemini AI", "AI / LLM"),
    "groq": ("Groq AI", "AI / LLM"),
    "openai": ("OpenAI", "AI / LLM"),
    "langchain": ("LangChain", "AI / LLM"),
    "docker": ("Docker", "DevOps"),
    "stripe": ("Stripe", "Payments"),
}

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("AWS Access Key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("GitHub Token", re.compile(r"gh[pousr]_[0-9a-zA-Z]{36}")),
    ("Google API Key", re.compile(r"AIza[0-9A-Za-z\-_]{35}")),
    ("Stripe Live Key", re.compile(r"sk_live_[0-9a-zA-Z]{24,}")),
    ("Private Key Block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("DB Connection String", re.compile(r"(?i)(?:mongodb|postgres|postgresql|mysql|redis)://[^\s'\"]{10,}")),
    ("Hardcoded Secret/Key", re.compile(r"(?i)(?:api_key|secret_key|password|passwd)\s*[=:]\s*['\"][^'\"]{10,}['\"]")),
]

BLOCK_COMMENT_MARKERS: dict[str, tuple[tuple[str, str], ...]] = {
    "Python": (('"""', '"""'), ("'''", "'''")),
    "JavaScript": (("/*", "*/"),),
    "JavaScript (JSX)": (("/*", "*/"),),
    "TypeScript": (("/*", "*/"),),
    "TypeScript (TSX)": (("/*", "*/"),),
    "Java": (("/*", "*/"),),
    "Kotlin": (("/*", "*/"),),
    "Go": (("/*", "*/"),),
    "Rust": (("/*", "*/"),),
    "C": (("/*", "*/"),),
    "C++": (("/*", "*/"),),
    "C/C++ Header": (("/*", "*/"),),
    "C#": (("/*", "*/"),),
    "PHP": (("/*", "*/"),),
    "Swift": (("/*", "*/"),),
    "Dart": (("/*", "*/"),),
    "CSS": (("/*", "*/"),),
    "SCSS": (("/*", "*/"),),
    "Sass": (("/*", "*/"),),
    "LESS": (("/*", "*/"),),
    "HTML": (("<!--", "-->"),),
    "SQL": (("/*", "*/"),),
}

TEST_FILE_PATTERN = re.compile(
    r"^(?:(?:test_.*)|(?:.*_test\.[a-z0-9]+)|(?:.*\.(?:test|spec)\.[a-z0-9]+))$",
    re.IGNORECASE,
)
TEST_CLASS_PATTERN = re.compile(r".*(?:Test|Tests|Spec)\.(?:cs|java|kt|swift|rb|php)$")
TEST_DIR_PATTERN = re.compile(r"(?:^|/)(?:tests?|__tests__|specs?)/", re.IGNORECASE)

API_ROUTE_PATTERN = re.compile(
    r"@(?:app|router)\.(?:get|post|put|delete|patch)\(|"
    r"\[Http(?:Get|Post|Put|Delete|Patch)\b|"
    r"\bpath\(['\"][^'\"]+['\"]|"
    r"(?:app|router)\.(?:get|post|put|delete)\(['\"]"
)
DB_MODEL_PATTERN = re.compile(
    r"class\s+\w+\(.*(?:models\.Model|Base|TenantAwareModel|TimeStampedModel|DbContext)\)|"
    r"\bDbSet<[^>]+>|"
    r"CREATE\s+TABLE\s+",
    re.IGNORECASE,
)


def safe_extract_zip(zip_path: Path, dest_dir: Path) -> None:
    """Safely extract a ZIP file while blocking Zip-Slip and Zip-Bomb attacks."""
    dest_resolved = dest_dir.resolve()
    total_size = 0
    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = zf.infolist()
        if len(infos) > MAX_ZIP_FILES:
            raise ValueError(f"ZIP contains too many entries ({len(infos)} > {MAX_ZIP_FILES}).")
        for info in infos:
            total_size += info.file_size
            if total_size > MAX_UNCOMPRESSED_BYTES:
                raise ValueError("ZIP uncompressed size exceeds the 350 MB safety limit.")
            target = (dest_dir / info.filename).resolve()
            if target != dest_resolved and dest_resolved not in target.parents:
                raise ValueError(f"Unsafe path in ZIP archive: {info.filename}")
        zf.extractall(dest_dir)


def _block_comment_line_indexes(lines: list[str], language: str) -> set[int]:
    """Return the indexes of lines that belong to block comments or docstrings."""
    markers = BLOCK_COMMENT_MARKERS.get(language, ())
    if not markers:
        return set()
    inside: str | None = None
    flagged: set[int] = set()
    for idx, line in enumerate(lines):
        if inside is not None:
            flagged.add(idx)
            if inside in line:
                inside = None
            continue
        for start, end in markers:
            pos = line.find(start)
            if pos == -1:
                continue
            if end in line[pos + len(start):]:
                flagged.add(idx)
            else:
                inside = end
                flagged.add(idx)
            break
    return flagged


def _is_test_file(file_name: str) -> bool:
    """Match real test file names, so `latest.py` or `contest.js` never count as tests."""
    return bool(TEST_FILE_PATTERN.match(file_name) or TEST_CLASS_PATTERN.match(file_name))


def _count_lines(content: str, language: str) -> tuple[int, int, int, int]:
    """Return (total_lines, code_lines, blank_lines, comment_lines)."""
    lines = content.splitlines()
    total = len(lines)
    blank = 0
    comment = 0
    prefixes = LINE_COMMENT_PREFIXES.get(language, ())
    block_indexes = _block_comment_line_indexes(lines, language)
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            blank += 1
        elif idx in block_indexes or (prefixes and stripped.startswith(prefixes)):
            comment += 1
    code = max(0, total - blank - comment)
    return total, code, blank, comment


def _extract_dependencies(file_paths: list[Path]) -> list[dict[str, str]]:
    """Extract package dependencies from package.json, requirements.txt, and .csproj."""
    deps: list[dict[str, str]] = []
    seen: set[str] = set()

    for fp in file_paths:
        name = fp.name.lower()
        try:
            if name == "package.json":
                data = json.loads(fp.read_text(encoding="utf-8", errors="ignore"))
                for section in ("dependencies", "devDependencies"):
                    for pkg, ver in (data.get(section) or {}).items():
                        if pkg not in seen:
                            seen.add(pkg)
                            deps.append({"name": pkg, "version": str(ver), "source": "npm"})
            elif name == "requirements.txt":
                for line in fp.read_text(encoding="utf-8", errors="ignore").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#") or line.startswith("-"):
                        continue
                    pkg = re.split(r"[=<>!~;\[]", line, maxsplit=1)[0].strip()
                    if pkg and pkg not in seen:
                        seen.add(pkg)
                        deps.append({"name": pkg, "version": line[len(pkg):].strip() or "*", "source": "pip"})
            elif name.endswith(".csproj"):
                tree = ET.fromstring(fp.read_text(encoding="utf-8", errors="ignore"))
                for elem in tree.iter():
                    if elem.tag.endswith("PackageReference"):
                        pkg = elem.attrib.get("Include") or ""
                        ver = elem.attrib.get("Version") or "*"
                        if pkg and pkg not in seen:
                            seen.add(pkg)
                            deps.append({"name": pkg, "version": ver, "source": "NuGet"})
        except Exception:
            continue
        if len(deps) >= 60:
            break

    return deps[:60]


def _detect_frameworks(file_paths: list[Path]) -> list[dict[str, str]]:
    """Detect frameworks, databases, and AI/cloud tools from manifests and files."""
    found: dict[str, dict[str, str]] = {}
    manifest_names = {
        "package.json", "requirements.txt", "pyproject.toml", "pipfile",
        "pom.xml", "build.gradle", "composer.json", "pubspec.yaml",
        "dockerfile", "docker-compose.yml", "docker-compose.yaml",
    }

    for fp in file_paths:
        name_lower = fp.name.lower()
        if name_lower == "dockerfile" or "docker-compose" in name_lower:
            found["Docker"] = {"name": "Docker", "category": "DevOps"}
        if name_lower in manifest_names or name_lower.endswith(".csproj"):
            try:
                text = fp.read_text(encoding="utf-8", errors="ignore").lower()
            except OSError:
                continue
            for kw, (display, cat) in FRAMEWORK_SIGNATURES.items():
                if kw in text:
                    found[display] = {"name": display, "category": cat}

    return sorted(found.values(), key=lambda x: (x["category"], x["name"]))


def _classify_project_type(frameworks: list[dict[str, str]], languages: list[dict[str, Any]], has_api: bool, has_db: bool) -> str:
    """Infer a concise architecture classification label."""
    cats = {fw["category"] for fw in frameworks}
    names = {fw["name"] for fw in frameworks}
    lang_names = {l["language"] for l in languages if l["is_code"]}

    if "Flutter" in names or "Dart" in lang_names:
        return "Cross-Platform Mobile Application"
    if ("Backend" in cats or "Full-Stack" in cats) and ("Razor" in lang_names or "Frontend" in cats or "HTML" in lang_names):
        return "Full-Stack Web Application"
    if "Backend" in cats or "API" in cats or has_api:
        return "Backend API & Services" if not has_db else "Database-Backed API Service"
    if "Frontend" in cats:
        return "Frontend Single-Page Application (SPA)"
    if "C#" in lang_names or "Python" in lang_names:
        return "Software / CLI Application"
    return "General Codebase"


def _build_folder_tree(root: Path, max_nodes: int = 80) -> list[dict[str, Any]]:
    """Build a compact top-level folder summary with file & folder counts."""
    tree: list[dict[str, Any]] = []
    try:
        entries = sorted(root.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
    except OSError:
        return tree

    for entry in entries:
        if entry.name in IGNORE_DIRS or entry.name == "__MACOSX":
            continue
        if entry.is_dir():
            f_count = 0
            d_count = 0
            for _, dirs, files in os.walk(entry):
                dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
                d_count += len(dirs)
                f_count += len(files)
            tree.append({
                "name": entry.name,
                "type": "folder",
                "files": f_count,
                "subfolders": d_count,
            })
        else:
            try:
                kb = round(entry.stat().st_size / 1024, 1)
            except OSError:
                kb = 0.0
            tree.append({
                "name": entry.name,
                "type": "file",
                "size_kb": kb,
            })
        if len(tree) >= max_nodes:
            break
    return tree


def _compute_ai_likelihood(
    code_file_stats: list[dict[str, Any]],
    duplicate_hashes: int,
) -> dict[str, Any]:
    """Estimate AI-generated vs human-written code likelihood using structural heuristics."""
    if not code_file_stats:
        return {
            "ai_percent": 0,
            "human_percent": 100,
            "verdict": "Insufficient Code",
            "confidence": "Low",
            "signals": [],
        }

    loc_values = [s["code_lines"] for s in code_file_stats if s["code_lines"] >= 5]
    comment_ratios = [
        (s["comment_lines"] / s["code_lines"]) if s["code_lines"] > 0 else 0.0
        for s in code_file_stats
        if s["code_lines"] >= 10
    ]

    uniformity_score = 0.0
    if len(loc_values) >= 3:
        mean = sum(loc_values) / len(loc_values)
        var = sum((x - mean) ** 2 for x in loc_values) / len(loc_values)
        cv = math.sqrt(var) / (mean + 1e-6)
        uniformity_score = max(0.0, min(1.0, 1.0 / (1.0 + cv)))

    dup_ratio = min(1.0, (duplicate_hashes / max(1, len(code_file_stats))) * 3.0)

    comment_signal = 0.0
    if comment_ratios:
        avg_comment = sum(comment_ratios) / len(comment_ratios)
        if 0.12 <= avg_comment <= 0.40:
            comment_signal = 0.65
        elif avg_comment > 0.40:
            comment_signal = 0.45
        else:
            comment_signal = 0.20

    snake_count = sum(1 for s in code_file_stats if "_" in s["name"])
    naming_score = snake_count / len(code_file_stats)

    raw_score = (
        0.35 * uniformity_score
        + 0.25 * dup_ratio
        + 0.25 * comment_signal
        + 0.15 * naming_score
    )
    ai_pct = max(5, min(95, round(raw_score * 100)))
    human_pct = 100 - ai_pct

    if ai_pct >= 60:
        verdict = "High AI Assistance Detected"
    elif ai_pct >= 35:
        verdict = "AI-Assisted / Hybrid Engineering"
    else:
        verdict = "Primarily Human-Authored"

    confidence = "High" if len(code_file_stats) >= 30 else "Medium" if len(code_file_stats) >= 10 else "Low"

    return {
        "ai_percent": ai_pct,
        "human_percent": human_pct,
        "verdict": verdict,
        "confidence": confidence,
        "signals": [
            {"label": "Structure Uniformity", "value": f"{round(uniformity_score * 100)}%"},
            {"label": "Pattern Duplication", "value": f"{round(dup_ratio * 100)}%"},
            {"label": "Comment / Doc Density", "value": f"{round(comment_signal * 100)}%"},
            {"label": "Naming Consistency", "value": f"{round(naming_score * 100)}%"},
        ],
    }


def _compute_quality_score(
    code_lines: int,
    has_readme: bool,
    has_license: bool,
    has_tests: bool,
    has_ci: bool,
    secrets_count: int,
    duplicate_count: int,
    code_files_count: int,
) -> dict[str, Any]:
    """Compute a transparent 0-100 project quality score and letter grade."""
    score = 20  # base for valid source project
    if code_lines >= 1000:
        score += 15
    elif code_lines >= 200:
        score += 8
    if has_readme:
        score += 15
    if has_tests:
        score += 20
    if has_ci:
        score += 10
    if has_license:
        score += 5
    if secrets_count == 0:
        score += 15
    else:
        score -= min(20, secrets_count * 5)
    if code_files_count > 0 and (duplicate_count / code_files_count) > 0.15:
        score -= 10

    score = max(0, min(100, score))
    grade = "A+" if score >= 90 else "A" if score >= 80 else "B" if score >= 65 else "C" if score >= 50 else "D"
    return {"score": score, "grade": grade}


def analyze_directory(root: Path, project_name: str, source_type: str = "ZIP Archive") -> dict[str, Any]:
    """Run full all-in-one static analysis on a project directory."""
    top_entries = [p for p in root.iterdir() if p.name != "__MACOSX"]
    if len(top_entries) == 1 and top_entries[0].is_dir():
        root = top_entries[0]
        if project_name in {"upload", "project"} or project_name.endswith("-main"):
            project_name = root.name or project_name

    total_folders = 0
    ignored_folders = 0
    all_files: list[Path] = []

    for dirpath, dirnames, filenames in os.walk(root):
        kept_dirs = []
        for d in dirnames:
            if d in IGNORE_DIRS or d == "__MACOSX":
                ignored_folders += 1
            else:
                kept_dirs.append(d)
                total_folders += 1
        dirnames[:] = kept_dirs
        for fname in filenames:
            all_files.append(Path(dirpath) / fname)

    lang_stats: dict[str, dict[str, int]] = defaultdict(
        lambda: {"files": 0, "code_lines": 0, "blank_lines": 0, "comment_lines": 0, "total_lines": 0}
    )
    code_file_stats: list[dict[str, Any]] = []
    hashes: dict[str, int] = defaultdict(int)
    secrets: list[dict[str, str]] = []

    has_readme = False
    has_license = False
    has_tests = False
    has_ci = False
    total_size_bytes = 0
    api_endpoints_count = 0
    db_models_count = 0

    for fp in all_files:
        rel_path = str(fp.relative_to(root)).replace("\\", "/")
        name_lower = fp.name.lower()
        ext = fp.suffix.lower()

        if name_lower.startswith("readme"):
            has_readme = True
        if name_lower in {"license", "license.md", "license.txt", "licence"}:
            has_license = True
        if TEST_DIR_PATTERN.search(rel_path) or _is_test_file(fp.name):
            has_tests = True
        if ".github/workflows" in rel_path.lower() or name_lower in {".gitlab-ci.yml", "jenkinsfile"}:
            has_ci = True

        try:
            fsize = fp.stat().st_size
            total_size_bytes += fsize
        except OSError:
            continue

        lang = LANGUAGE_BY_EXT.get(ext)
        if not lang and name_lower in {"dockerfile", "makefile"}:
            lang = name_lower.capitalize()
        if not lang or fsize > MAX_READ_FILE_BYTES:
            continue

        try:
            raw = fp.read_bytes()
        except OSError:
            continue

        if b"\x00" in raw[:4096]:
            continue

        content = raw.decode("utf-8", errors="ignore")
        tot, code, blank, comment = _count_lines(content, lang)

        st = lang_stats[lang]
        st["files"] += 1
        st["code_lines"] += code
        st["blank_lines"] += blank
        st["comment_lines"] += comment
        st["total_lines"] += tot

        if lang not in NON_CODE_LANGUAGES:
            file_hash = hashlib.sha256(raw).hexdigest()
            hashes[file_hash] += 1
            code_file_stats.append({
                "name": fp.name,
                "path": rel_path,
                "language": lang,
                "code_lines": code,
                "comment_lines": comment,
                "total_lines": tot,
                "size_kb": round(fsize / 1024, 1),
            })
            api_endpoints_count += len(API_ROUTE_PATTERN.findall(content))
            db_models_count += len(DB_MODEL_PATTERN.findall(content))

        if len(secrets) < 50:
            for secret_type, pattern in SECRET_PATTERNS:
                if pattern.search(content):
                    secrets.append({"type": secret_type, "file": rel_path})
                    break

    duplicate_count = sum(c - 1 for c in hashes.values() if c > 1)
    total_code_lines = sum(
        v["code_lines"] for k, v in lang_stats.items() if k not in NON_CODE_LANGUAGES
    )
    total_all_lines = sum(v["total_lines"] for k, v in lang_stats.items() if k not in NON_CODE_LANGUAGES)
    total_comments = sum(
        v["comment_lines"] for k, v in lang_stats.items() if k not in NON_CODE_LANGUAGES
    )
    total_blanks = sum(
        v["blank_lines"] for k, v in lang_stats.items() if k not in NON_CODE_LANGUAGES
    )

    languages_breakdown = []
    for lang_name, st in sorted(lang_stats.items(), key=lambda item: -item[1]["code_lines"]):
        pct = round((st["code_lines"] / total_code_lines) * 100, 1) if total_code_lines > 0 and lang_name not in NON_CODE_LANGUAGES else 0.0
        languages_breakdown.append({
            "language": lang_name,
            "is_code": lang_name not in NON_CODE_LANGUAGES,
            "files": st["files"],
            "code_lines": st["code_lines"],
            "comment_lines": st["comment_lines"],
            "blank_lines": st["blank_lines"],
            "total_lines": st["total_lines"],
            "percent": pct,
        })

    frameworks = _detect_frameworks(all_files)
    dependencies = _extract_dependencies(all_files)
    ai_estimate = _compute_ai_likelihood(code_file_stats, duplicate_count)
    largest_files = sorted(code_file_stats, key=lambda x: -x["code_lines"])[:12]
    folder_tree = _build_folder_tree(root)
    quality = _compute_quality_score(
        total_code_lines, has_readme, has_license, has_tests, has_ci,
        len(secrets), duplicate_count, len(code_file_stats),
    )

    primary_language = next(
        (l["language"] for l in languages_breakdown if l["is_code"]),
        "Unknown",
    )
    project_type = _classify_project_type(
        frameworks, languages_breakdown, api_endpoints_count > 0, db_models_count > 0
    )

    return {
        "project_name": project_name,
        "source_type": source_type,
        "project_type": project_type,
        "quality": quality,
        "summary": {
            "total_folders": total_folders,
            "ignored_folders": ignored_folders,
            "total_files": len(all_files),
            "code_files": len(code_file_stats),
            "code_lines": total_code_lines,
            "comment_lines": total_comments,
            "blank_lines": total_blanks,
            "total_lines": total_all_lines,
            "total_size_mb": round(total_size_bytes / (1024 * 1024), 2),
            "primary_language": primary_language,
            "duplicate_files": duplicate_count,
            "api_endpoints": api_endpoints_count,
            "db_models": db_models_count,
        },
        "languages": languages_breakdown,
        "frameworks": frameworks,
        "dependencies": dependencies,
        "folder_tree": folder_tree,
        "ai_analysis": ai_estimate,
        "health": {
            "has_readme": has_readme,
            "has_license": has_license,
            "has_tests": has_tests,
            "has_ci": has_ci,
            "secrets_count": len(secrets),
            "secrets": secrets,
        },
        "largest_files": largest_files,
    }
