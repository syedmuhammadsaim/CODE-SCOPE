"""
CodeScope — All-in-One Project Intelligence Web Application
Supports both ZIP archive upload and direct public GitHub repository URL scanning.
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import datetime as dt
import io
import os
import re
import shutil
import tarfile
import tempfile
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import requests
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from requests.adapters import HTTPAdapter

from ai_reviewer import generate_ai_summary, load_local_env
from analyzer import IGNORE_DIRS, LANGUAGE_BY_EXT, MAX_READ_FILE_BYTES, analyze_directory, safe_extract_zip

BASE_DIR = Path(__file__).resolve().parent
load_local_env(BASE_DIR / ".env")
TEMPLATES = Jinja2Templates(directory=str(BASE_DIR / "templates"))
MAX_UPLOAD_BYTES = 150 * 1024 * 1024  # 150 MB
MAX_CONCURRENT_SCANS = 3
_SCAN_SEMAPHORE = asyncio.Semaphore(MAX_CONCURRENT_SCANS)
GITHUB_URL_RE = re.compile(
    r"^(?:https?://)?(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?(?:/(?:tree|blob|releases|issues|pulls).*)?/?$"
)

app = FastAPI(
    title="CODE-SCOPE — All-in-One Project Intelligence",
    version="2.0.0",
    description="Free online static analysis for .zip project archives and public GitHub repositories: files, LOC, tech stack, dependencies, secrets and AI-code estimation.",
)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


class GitHubScanRequest(BaseModel):
    url: str


def _site_origin(request: Request) -> str:
    """Public origin of the deployment, used for canonical, sitemap and social URLs."""
    override = os.environ.get("SITE_URL", "").strip().rstrip("/")
    if override:
        return override
    origin = str(request.base_url).rstrip("/")
    if origin.startswith("http://") and "127.0.0.1" not in origin and "localhost" not in origin:
        origin = "https://" + origin[len("http://"):]
    return origin


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    """Render the All-in-One project intelligence dashboard."""
    return TEMPLATES.TemplateResponse(
        request,
        "index.html",
        {
            "base_url": _site_origin(request),
            "google_site_verification": os.environ.get("GOOGLE_SITE_VERIFICATION", "").strip(),
        },
    )


@app.get("/robots.txt", include_in_schema=False, response_class=PlainTextResponse)
async def robots_txt(request: Request) -> PlainTextResponse:
    """Crawler rules with an absolute sitemap URL so it works on any deployed domain."""
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /api/\n"
        "Disallow: /health\n"
        "\n"
        f"Sitemap: {_site_origin(request)}/sitemap.xml\n"
    )
    return PlainTextResponse(body)


@app.get("/sitemap.xml", include_in_schema=False)
async def sitemap_xml(request: Request) -> Response:
    """Single-page sitemap generated from the real origin, with a real lastmod date."""
    try:
        updated = dt.date.fromtimestamp((BASE_DIR / "templates" / "index.html").stat().st_mtime)
    except OSError:
        updated = dt.date.today()
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url>\n"
        f"    <loc>{_site_origin(request)}/</loc>\n"
        f"    <lastmod>{updated.isoformat()}</lastmod>\n"
        "    <changefreq>weekly</changefreq>\n"
        "    <priority>1.0</priority>\n"
        "  </url>\n"
        "</urlset>\n"
    )
    return Response(content=xml, media_type="application/xml")


@app.get("/health", include_in_schema=False)
async def health() -> JSONResponse:
    """Lightweight uptime probe used by the hosting platform and uptime monitors."""
    return JSONResponse({"status": "ok", "version": app.version})


@app.get("/llms.txt", include_in_schema=False)
async def llms_txt() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "llms.txt", media_type="text/plain")


@app.get("/favicon.ico", include_in_schema=False)
async def favicon() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "favicon.ico", media_type="image/x-icon")


@app.get("/apple-touch-icon.png", include_in_schema=False)
@app.get("/apple-touch-icon-precomposed.png", include_in_schema=False)
async def apple_touch_icon() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "apple-touch-icon.png", media_type="image/png")


@app.get("/site.webmanifest", include_in_schema=False)
async def site_webmanifest() -> FileResponse:
    return FileResponse(
        BASE_DIR / "static" / "site.webmanifest",
        media_type="application/manifest+json",
    )


@app.get("/{filename}.html", include_in_schema=False)
async def search_console_file(filename: str) -> FileResponse:
    """Serve Google Search Console HTML verification files kept in static/."""
    if not filename.startswith("google"):
        raise HTTPException(status_code=404)
    path = BASE_DIR / "static" / f"{filename}.html"
    if not path.is_file():
        raise HTTPException(status_code=404)
    return FileResponse(path, media_type="text/html")


def _safe_extract_tar(tar: tarfile.TarFile, dest: Path) -> None:
    """Extract a repository tarball, blocking path traversal on every Python version."""
    try:
        tar.extractall(path=dest, filter="data")
        return
    except TypeError:
        pass
    except tarfile.TarError as exc:
        raise ValueError(f"Invalid repository archive: {exc}") from exc

    dest_resolved = dest.resolve()
    for member in tar.getmembers():
        target = (dest / member.name).resolve()
        if target != dest_resolved and dest_resolved not in target.parents:
            raise ValueError(f"Unsafe path in repository archive: {member.name}")
        if member.issym() or member.islnk():
            continue
        tar.extract(member, path=dest)


def _read_readme_excerpt(root: Path) -> str:
    """Return a short README excerpt (if present) for AI architecture context."""
    for candidate in (root, *(p for p in root.iterdir() if p.is_dir())):
        for name in ("README.md", "readme.md", "README.txt", "README"):
            fp = candidate / name
            if fp.is_file():
                try:
                    return fp.read_text(encoding="utf-8", errors="ignore")[:1500]
                except OSError:
                    pass
    return ""


@app.post("/api/analyze")
async def analyze_zip(file: UploadFile = File(...)) -> JSONResponse:
    """Accept a .zip project upload, scan it safely in a temp folder, and return full metrics."""
    filename = file.filename or "project.zip"
    if not filename.lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="Please upload a valid .zip archive.")

    with tempfile.TemporaryDirectory(prefix="codescope_zip_") as tmp_dir:
        tmp_path = Path(tmp_dir)
        zip_path = tmp_path / "upload.zip"
        extract_dir = tmp_path / "extracted"
        extract_dir.mkdir(parents=True, exist_ok=True)

        written = 0
        with zip_path.open("wb") as out:
            while chunk := await file.read(1024 * 1024):
                written += len(chunk)
                if written > MAX_UPLOAD_BYTES:
                    raise HTTPException(status_code=413, detail="ZIP file exceeds the 150 MB upload limit.")
                out.write(chunk)

        try:
            safe_extract_zip(zip_path, extract_dir)
        except zipfile.BadZipFile as exc:
            raise HTTPException(status_code=400, detail="The uploaded file is not a valid or intact ZIP archive.") from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        project_name = Path(filename).stem
        async with _SCAN_SEMAPHORE:
            result = await run_in_threadpool(analyze_directory, extract_dir, project_name, "ZIP Archive")
            readme_excerpt = _read_readme_excerpt(extract_dir)
            result["ai_review"] = await run_in_threadpool(generate_ai_summary, result, readme_excerpt)
        return JSONResponse(content=result)


def _fast_fetch_github_tree(owner: str, repo_name: str, target_dir: Path) -> bool:
    """
    Fast path: fetch repo tree via GitHub API and download only code/manifest/doc
    files in parallel using a Keep-Alive session (skips heavy images/videos/binaries).
    Returns True on success, False to fall back to tarball download.
    """
    session = requests.Session()
    session.mount("https://", HTTPAdapter(pool_connections=24, pool_maxsize=24))
    session.headers.update({"User-Agent": "CODE-SCOPE/2.0"})

    tree_url = f"https://api.github.com/repos/{owner}/{repo_name}/git/trees/HEAD?recursive=1"
    try:
        resp = session.get(tree_url, timeout=15)
        if resp.status_code != 200:
            session.close()
            return False
        payload = resp.json()
        if payload.get("truncated"):
            session.close()
            return False
        entries = payload.get("tree", [])
    except Exception:
        session.close()
        return False

    target_dir.mkdir(parents=True, exist_ok=True)
    special_names = {"dockerfile", "makefile", "license", "license.md", "license.txt", "licence", "requirements.txt", "package.json"}
    blobs_to_fetch: list[str] = []

    for item in entries:
        rel = item.get("path", "")
        parts = rel.split("/")
        if any(p in IGNORE_DIRS or p == "__MACOSX" for p in parts[:-1]):
            continue
        if item.get("type") == "tree":
            if parts[-1] not in IGNORE_DIRS:
                (target_dir / rel).mkdir(parents=True, exist_ok=True)
        elif item.get("type") == "blob":
            ext = Path(rel).suffix.lower()
            name_lower = Path(rel).name.lower()
            size = int(item.get("size") or 0)
            is_wanted = (
                (ext in LANGUAGE_BY_EXT or name_lower in special_names or name_lower.startswith("readme"))
                and size <= MAX_READ_FILE_BYTES
            )
            if is_wanted:
                blobs_to_fetch.append(rel)

    downloaded: list[str] = []

    def download_blob(rel_path: str) -> None:
        raw_url = f"https://raw.githubusercontent.com/{owner}/{repo_name}/HEAD/{urllib.parse.quote(rel_path)}"
        try:
            r = session.get(raw_url, timeout=20)
        except requests.RequestException:
            return
        if r.status_code == 200:
            destination = target_dir / rel_path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(r.content)
            downloaded.append(rel_path)

    try:
        if blobs_to_fetch:
            with concurrent.futures.ThreadPoolExecutor(max_workers=24) as executor:
                list(executor.map(download_blob, blobs_to_fetch))
    finally:
        session.close()

    # An unreadable tree is fine, but a tree whose every blob download failed
    # (rate limit, outage, private repo) must fall back instead of returning an empty scan.
    return bool(downloaded) or not blobs_to_fetch


@app.post("/api/analyze-github")
async def analyze_github(payload: GitHubScanRequest) -> JSONResponse:
    """Fast-fetch via GitHub Tree API (or tarball fallback) and return full metrics."""
    repo_url = payload.url.strip().split("?", 1)[0].split("#", 1)[0].rstrip("/")
    match = GITHUB_URL_RE.match(repo_url)
    if not match:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid public GitHub repository URL (e.g., https://github.com/user/repo).",
        )

    owner, repo_name = match.group(1), match.group(2)

    with tempfile.TemporaryDirectory(prefix="codescope_gh_", ignore_cleanup_errors=True) as tmp_dir:
        target_dir = Path(tmp_dir) / repo_name
        used_fast = await run_in_threadpool(_fast_fetch_github_tree, owner, repo_name, target_dir)

        if not used_fast:
            async def _download_tarball(branch: str) -> bytes:
                url = f"https://codeload.github.com/{owner}/{repo_name}/tar.gz/refs/heads/{branch}"

                def _fetch() -> bytes:
                    req = urllib.request.Request(url, headers={"User-Agent": "CODE-SCOPE"})
                    with urllib.request.urlopen(req, timeout=180) as resp:
                        return resp.read()

                return await run_in_threadpool(_fetch)

            tarball_bytes = None
            download_error = None
            for branch in ("main", "master"):
                try:
                    tarball_bytes = await _download_tarball(branch)
                    break
                except Exception as exc:
                    download_error = exc

            if tarball_bytes is None:
                raise HTTPException(
                    status_code=400,
                    detail="Could not download the repository archive. Please verify the repo is public and the URL is correct. (Download failed: {err})".format(err=download_error),
                )

            target_dir.mkdir(parents=True, exist_ok=True)
            try:
                with tarfile.open(fileobj=io.BytesIO(tarball_bytes), mode="r:gz") as tar:
                    _safe_extract_tar(tar, tmp_dir)
            except (tarfile.TarError, ValueError) as exc:
                raise HTTPException(status_code=400, detail=f"Could not unpack the repository archive: {exc}") from exc

            top_level = next((p for p in Path(tmp_dir).iterdir() if p.is_dir() and p != target_dir), None)
            if top_level is None:
                raise HTTPException(status_code=400, detail="The repository archive was empty or could not be unpacked.")
            for item in top_level.iterdir():
                dest = target_dir / item.name
                if not dest.exists():
                    shutil.move(str(item), str(dest))

        async with _SCAN_SEMAPHORE:
            result = await run_in_threadpool(analyze_directory, target_dir, repo_name, "GitHub Repository")
            readme_excerpt = _read_readme_excerpt(target_dir)
            result["ai_review"] = await run_in_threadpool(generate_ai_summary, result, readme_excerpt)
        return JSONResponse(content=result)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8050, reload=True)
