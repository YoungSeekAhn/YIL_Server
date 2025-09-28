# frontend/app/main.py
import os
import json
import re
import urllib.request
from html import escape as _esc
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, PlainTextResponse

PORT = int(os.getenv("PORT", "3000"))
API_BASE = os.getenv("API_BASE", "http://backend:8000")
REPORT_URL = os.getenv("REPORT_URL", "/files/current/")  # 기본 current 폴더 임베드 권장
LANDING_FILE = os.getenv(
    "LANDING_FILE",
    str(Path(__file__).resolve().parent / "landing_page.html")
)

app = FastAPI()


@app.get("/health", response_class=PlainTextResponse)
def health():
    return "ok"


def _fetch_json(url: str):
    try:
        with urllib.request.urlopen(url, timeout=2500) as r:
            return json.loads(r.read().decode("utf-8", errors="ignore"))
    except Exception:
        return None


def _inject_dataset(html: str, api_base: str, report_url: str) -> str:
    """
    landing_page.html의 <body> 태그에
    data-api-base / data-report-url 속성을 추가 또는 치환한다.
    """
    def _set_attr(h: str, attr: str, val: str) -> str:
        val = _esc(val or "", quote=True)
        # 이미 존재하면 값만 교체
        pattern = rf'(<body\b[^>]*\s{attr}\s*=\s*["\'])([^"\']*)(["\'])'
        if re.search(pattern, h, flags=re.I):
            return re.sub(pattern, rf'\1{val}\3', h, count=1, flags=re.I)
        # 없으면 <body ...> 에 추가
        return re.sub(r'(<body\b)([^>]*)(>)', rf'\1\2 {attr}="{val}"\3', h, count=1, flags=re.I)

    h = html
    h = _set_attr(h, "data-api-base", api_base)
    h = _set_attr(h, "data-report-url", report_url)
    return h


def _load_landing_html() -> str:
    # 파일 읽기
    try:
        with open(LANDING_FILE, "r", encoding="utf-8") as f:
            raw = f.read()
    except Exception as e:
        # 파일이 없으면 간단한 fallback 페이지 반환
        meta = _fetch_json(f"{API_BASE}/latest") or {"generated_at": "unknown"}
        return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>YIL Dashboard (fallback)</title>
<style>body{{font-family:system-ui,Segoe UI,Arial;margin:24px}}</style></head>
<body>
  <h1>YIL – Stock Prediction</h1>
  <p>Last update: <b>{meta.get('generated_at','unknown')}</b></p>
  <p><a href="{REPORT_URL}" target="_blank">Open reports</a></p>
  <iframe src="{REPORT_URL}" style="width:100%;height:80vh;border:1px solid #ddd;border-radius:8px"></iframe>
  <p style="color:#888">Landing file not found: {LANDING_FILE} ({_esc(str(e))})</p>
</body></html>"""

    # 토큰 치환 우선 (선택적으로 {{API_BASE}}, {{REPORT_URL}} 사용 가능)
    if "{{API_BASE}}" in raw or "{{REPORT_URL}}" in raw:
        raw = raw.replace("{{API_BASE}}", _esc(API_BASE, quote=True))
        raw = raw.replace("{{REPORT_URL}}", _esc(REPORT_URL, quote=True))
        return raw

    # 토큰이 없으면 <body> 데이터 속성으로 주입
    return _inject_dataset(raw, API_BASE, REPORT_URL)


# 서버 시작 시 한 번 로드 (원하면 매 요청마다 로드하도록 바꿔도 됨)
LANDING_HTML = _load_landing_html()


@app.get("/", response_class=HTMLResponse)
def index():
    # 필요 시 매 요청마다 최신 파일을 읽고 싶다면 아래 한 줄로 교체:
    return HTMLResponse(_load_landing_html())
    #return HTMLResponse(LANDING_HTML)
