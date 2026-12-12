#!/usr/bin/env python3
"""Generate a deterministic 1M-line access log for the LogLens race."""
import random, subprocess, sys

PATHS = ["/api/v1/users", "/api/v1/orders", "/api/v1/products", "/api/v1/auth/login",
         "/api/v1/auth/refresh", "/api/v1/search", "/api/v1/cart", "/api/v1/payments",
         "/static/app.js", "/static/style.css", "/health", "/metrics",
         "/api/v1/users/profile", "/api/v1/orders/history", "/api/v1/recommendations",
         "/api/v2/feed", "/api/v2/events", "/web/home", "/web/pricing", "/web/docs",
         "/api/v1/notifications", "/api/v1/files/upload", "/api/v1/files/download",
         "/api/v1/reports/daily", "/api/v1/reports/weekly", "/api/v1/admin/stats",
         "/api/v1/admin/users", "/api/v1/billing/invoices", "/api/v1/support/tickets",
         "/api/v2/search/suggest", "/api/v2/users", "/api/v2/orders",
         "/cdn/assets/logo.png", "/cdn/assets/font.woff2", "/api/v1/geo/lookup",
         "/api/v1/weather", "/api/v1/news", "/api/v1/video/stream", "/api/v1/chat/send",
         "/api/v1/chat/history", "/api/v1/mail/send", "/api/v1/sms/send",
         "/api/v1/metrics/ingest", "/api/v1/trace/collect", "/internal/healthz",
         "/internal/readyz", "/api/v1/feature-flags", "/api/v1/config"]

rng = random.Random(20261211)
methods = ["GET"] * 70 + ["POST"] * 15 + ["PUT"] * 8 + ["DELETE"] * 7
lines = []
for i in range(1_000_000):
    ts = f"2026-12-11T{rng.randrange(24):02d}:{rng.randrange(60):02d}:{rng.randrange(60):02d}Z"
    m = rng.choice(methods)
    p = rng.choice(PATHS)
    r = rng.random()
    status = 200 if r < 0.86 else 201 if r < 0.90 else 301 if r < 0.93 else 404 if r < 0.97 else 500
    nbytes = rng.randrange(120, 9000)
    lat = rng.randrange(1, 400)
    lines.append(f"{ts} {m} {p} {status} {nbytes} {lat}")
out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/access.log"
with open(out, "w") as f:
    f.write("\n".join(lines) + "\n")
print("wrote", out, len(lines), "lines")
