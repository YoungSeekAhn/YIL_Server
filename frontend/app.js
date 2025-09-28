import 'dotenv/config';
import express from "express";
import cors from "cors";
import fetch from "node-fetch";

const app = express();
const PORT = process.env.PORT || 3000;
const API_BASE = process.env.API_BASE || "http://localhost:8000";
const REPORT_URL = process.env.REPORT_URL || "/files/YIL_H.html";

app.use(cors());
app.get("/health", (_, res) => res.send("ok"));

app.get("/", async (_, res) => {
  let meta = { generated_at: "unknown" };
  try {
    const r = await fetch(`${API_BASE}/latest`);
    if (r.ok) meta = await r.json();
  } catch (_) {}
  res.type("html").send(`<!doctype html>
<html><head><meta charset="utf-8"><title>YIL Dashboard</title>
<style>body{font-family:system-ui,Segoe UI,Arial;margin:24px}</style></head>
<body>
  <h1>YIL – Stock Prediction</h1>
  <p>Last update: <b>${meta.generated_at}</b></p>
  <p><a href="${REPORT_URL}" target="_blank">Open YIL_H.html</a></p>
  <iframe src="${REPORT_URL}" style="width:100%;height:80vh;border:1px solid #ddd;border-radius:8px"></iframe>
</body></html>`);
});

app.listen(PORT, () => console.log(`Frontend listening on http://localhost:${PORT}`));
