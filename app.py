"""
CodeScope — All-in-One Project Intelligence Web Application
Supports both ZIP archive upload and direct public GitHub repository URL scanning.
"""

from __future__ import annotations

import io
import re
import shutil
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from analyzer import analyze_directory, safe_extract_zip

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES = Jinja2Templates(directory=str(BASE_DIR / "templates"))
MAX_UPLOAD_BYTES = 150 * 1024 * 1024  # 150 MB
GITHUB_URL_RE = re.compile(
    r"^(?:https?://)?(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?(?:/(?:tree|blob|releases|issues|pulls).*)?/?$"
)

app = FastAPI(title="CODE-SCOPE — All-in-One Project Intelligence", version="2.0.0")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


class GitHubScanRequest(BaseModel):
    url: str


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    """Render the All-in-One project intelligence dashboard."""
    base_url = str(request.base_url).rstrip("/")
    return TEMPLATES.TemplateResponse(request, "index.html", {"base_url": base_url})


@app.get("/robots.txt", include_in_schema=False)
async def robots_txt() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "robots.txt", media_type="text/plain")


@app.get("/sitemap.xml", include_in_schema=False)
async def sitemap_xml() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "sitemap.xml", media_type="application/xml")


@app.get("/llms.txt", include_in_schema=False)
async def llms_txt() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "llms.txt", media_type="text/plain")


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
        result = analyze_directory(extract_dir, project_name, source_type="ZIP Archive")
        return JSONResponse(content=result)


@app.post("/api/analyze-github")
async def analyze_github(payload: GitHubScanRequest) -> JSONResponse:
    """Download a public GitHub repository tarball and return full metrics."""
    repo_url = payload.url.strip().split("?", 1)[0].split("#", 1)[0].rstrip("/")
    match = GITHUB_URL_RE.match(repo_url)
    if not match:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid public GitHub repository URL (e.g., https://github.com/user/repo).",
        )

    owner, repo_name = match.group(1), match.group(2)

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

    with tempfile.TemporaryDirectory(prefix="codescope_gh_", ignore_cleanup_errors=True) as tmp_dir:
        target_dir = Path(tmp_dir) / repo_name
        target_dir.mkdir(parents=True, exist_ok=True)

        with tarfile.open(fileobj=io.BytesIO(tarball_bytes), mode="r:gz") as tar:
            tar.extractall(path=tmp_dir, filter="data")

        top_level = next(p for p in Path(tmp_dir).iterdir() if p.is_dir())
        for item in top_level.iterdir():
            dest = target_dir / item.name
            if not dest.exists():
                shutil.move(str(item), str(dest))

        result = analyze_directory(target_dir, repo_name, source_type="GitHub Repository")
        return JSONResponse(content=result)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8050, reload=True)
