#!/bin/sh
set -e
DATA_DIR="${DATA_DIR:-/srv/data}"
REPORT_DIR="${REPORT_DIR:-/srv/reports}"
TMP_HTML="$REPORT_DIR/YIL_H.html.tmp"
OUT_HTML="$REPORT_DIR/YIL_H.html"

python /app/run.py

# 원자적 치환 (동일 파일시스템 내 rename)
[ -f "$TMP_HTML" ] && mv -f "$TMP_HTML" "$OUT_HTML"
