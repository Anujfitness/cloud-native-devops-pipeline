from time import perf_counter

from flask import Flask, Response, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = Flask(__name__)

REQUEST_COUNT = Counter(
    "app_http_requests_total",
    "Total HTTP requests handled by the application",
    ("method", "endpoint", "status"),
)
REQUEST_LATENCY = Histogram(
    "app_http_request_duration_seconds",
    "HTTP request duration in seconds",
    ("method", "endpoint"),
)


@app.before_request
def start_timer():
    request.start_time = perf_counter()


@app.after_request
def record_request(response):
    # Do not count /metrics itself; otherwise scrapes inflate the request metrics.
    if request.endpoint != "metrics":
        endpoint = request.endpoint or "unknown"
        method = request.method
        REQUEST_COUNT.labels(method, endpoint, str(response.status_code)).inc()
        elapsed = perf_counter() - getattr(request, "start_time", perf_counter())
        REQUEST_LATENCY.labels(method, endpoint).observe(elapsed)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    return response


@app.get("/")
def home():
    return """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cloud-Native DevOps Pipeline</title>
<style>body{font-family:Arial,sans-serif;max-width:850px;margin:8vh auto;padding:0 24px;background:#f4f6f9;color:#243447}main{background:white;padding:36px;border-radius:14px;box-shadow:0 8px 30px #14213d12}h1{color:#155eef}.tag{display:inline-block;background:#eef4ff;padding:7px 11px;border-radius:20px;margin:4px;font-size:14px}</style></head>
<body><main><h1>Cloud-Native DevOps Pipeline</h1>
<p>A containerized Flask application demonstrating CI/CD, Kubernetes deployment and observability.</p>
<p><strong>Maintainer:</strong> Anuj Khanduri</p>
<div><span class="tag">Docker</span><span class="tag">Kubernetes</span><span class="tag">Terraform</span><span class="tag">CI/CD</span><span class="tag">Prometheus</span><span class="tag">Grafana</span></div>
<p>Endpoints: <a href="/health">health</a> · <a href="/metrics">metrics</a></p>
</main></body></html>"""


@app.get("/health")
def health():
    return jsonify(status="healthy"), 200


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
