from flask import Flask, jsonify
from prometheus_client import Counter, Histogram, generate_latest
import time

app = Flask(__name__)

REQUEST_COUNT = Counter(
    'app_requests_total', 
    'Total HTTP Requests', 
    ['method', 'endpoint', 'http_status']
)
REQUEST_LATENCY = Histogram(
    'app_request_latency_seconds', 
    'Request latency in seconds', 
    ['endpoint']
)

@app.route('/')
def home():
    start_time = time.time()
    REQUEST_COUNT.labels(method='GET', endpoint='/', http_status=200).inc()
    REQUEST_LATENCY.labels(endpoint='/').observe(time.time() - start_time)
    return """
    <html>
        <head><title>Anuj Khanduri | DevOps Capstone</title></head>
        <body style="font-family: Arial, sans-serif; text-align: center; margin-top: 50px; background-color: #f4f6f9;">
            <h1 style="color: #2c3e50;">Cloud-Native End-to-End DevOps Pipeline</h1>
            <p style="font-size: 18px; color: #34495e;">Deployed by <strong>Anuj Khanduri</strong> on AWS EKS</p>
            <p style="color: #7f8c8d;">Tech Stack: Terraform | Jenkins | GitLab CI | Docker | Kubernetes | Prometheus | Grafana</p>
        </body>
    </html>
    """

@app.route('/health')
def health():
    REQUEST_COUNT.labels(method='GET', endpoint='/health', http_status=200).inc()
    return jsonify({"status": "healthy"}), 200

@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': 'text/plain; charset=utf-8'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
