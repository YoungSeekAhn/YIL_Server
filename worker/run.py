import os, json
from datetime import datetime

DATA_DIR = os.getenv("DATA_DIR","/srv/data")
REPORT_DIR = os.getenv("REPORT_DIR","/srv/reports")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

# TODO: 실제 예측 결과를 생성/반영
pred = {"ticker":"005930","predicted_return":0.0123}
now = datetime.now().isoformat(timespec="seconds")

# 1) HTML 임시 파일 생성
html = f"""<!doctype html><html><head><meta charset="utf-8"><title>YIL_H</title></head>
<body><h1>Stock Prediction Report</h1>
<p>Generated: {now}</p>
<p>Ticker: {pred["ticker"]} | Return: {pred["predicted_return"]}</p>
</body></html>"""
with open(os.path.join(REPORT_DIR,"YIL_H.html.tmp"),"w",encoding="utf-8") as f:
    f.write(html)

# 2) latest.json 업데이트
latest = {"generated_at": now, "summary": pred}
with open(os.path.join(DATA_DIR,"latest.json"),"w",encoding="utf-8") as f:
    json.dump(latest, f, ensure_ascii=False)

# 3) history 적재
with open(os.path.join(DATA_DIR,"history.jsonl"),"a",encoding="utf-8") as f:
    f.write(json.dumps({"ts": now, **pred}, ensure_ascii=False)+"\n")
