# backend/app/main.py
import os
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict

from fastapi import FastAPI
from fastapi.responses import JSONResponse

# 환경변수 (docker-compose.yml과 일치)
DATA_DIR = os.getenv("DATA_DIR", "/srv/data")
REPORT_DIR = os.getenv("REPORT_DIR", "/srv/reports")

app = FastAPI()


# ---------- 유틸 ----------
def _list_html_files(report_dir: str) -> List[Dict]:
    """
    report_dir 내의 *.html 파일 목록을 최신순(mtime desc)으로 반환.
    각 항목: {name, url, mtime, mtime_iso, size}
    """
    p = Path(report_dir)
    items: List[Dict] = []
    if p.exists() and p.is_dir():
        for f in p.glob("*.html"):
            try:
                st = f.stat()
                items.append({
                    "name": f.name,
                    "url": f"/files/{f.name}",  # Caddy가 정적으로 서빙
                    "mtime": st.st_mtime,
                    "mtime_iso": datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
                    "size": st.st_size
                })
            except Exception:
                # 개별 파일 오류는 무시하고 계속
                pass
    # 최신순 정렬
    items.sort(key=lambda x: x["mtime"], reverse=True)
    return items


# ---------- Health ----------
@app.get("/health")
def health():
    return {"status": "ok"}


# ---------- Data API (/latest, /history) ----------
@app.get("/latest")
def latest():
    """
    최신 메타 정보 반환 (worker가 쓰는 latest.json)
    """
    meta_path = os.path.join(DATA_DIR, "latest.json")
    if os.path.exists(meta_path):
        with open(meta_path, "r", encoding="utf-8") as f:
            return JSONResponse(json.load(f))
    return {"generated_at": None, "status": "no-data"}


@app.get("/history")
def history(limit: int = 50):
    """
    히스토리 JSONL을 최신부터 최대 limit개 반환
    """
    hist_path = os.path.join(DATA_DIR, "history.jsonl")
    out: List[Dict] = []
    if os.path.exists(hist_path):
        with open(hist_path, "r", encoding="utf-8") as f:
            for line in reversed(list(f)):
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
                if len(out) >= limit:
                    break
    return out


# ---------- Report Files API (/api/files, /api/latest_file) ----------
@app.get("/api/files")
def list_files(limit: int = 200):
    """
    REPORT_DIR 내 HTML 파일 목록(최신순). limit로 개수 제한.
    """
    files = _list_html_files(REPORT_DIR)
    if limit and limit > 0:
        files = files[:limit]
    return JSONResponse(files)


@app.get("/api/latest_file")
def latest_file():
    """
    REPORT_DIR 내 가장 최신 HTML 파일 1개 반환.
    """
    files = _list_html_files(REPORT_DIR)
    return JSONResponse(files[0] if files else {})


# ---------- 로컬 실행 ----------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000)
