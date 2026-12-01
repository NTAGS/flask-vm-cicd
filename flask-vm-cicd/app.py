import os
import socket
from datetime import datetime, timezone
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)
APP_NAME = os.getenv("APP_NAME", "Flask VM CI/CD Demo")
APP_VERSION = os.getenv("APP_VERSION", "local-dev")
APP_ENVIRONMENT = os.getenv("APP_ENVIRONMENT", "development")
GREETING_MESSAGE = os.getenv("GREETING_MESSAGE", "Hello from the Flask VM deployment!")
DEPLOYED_COMMIT = os.getenv("DEPLOYED_COMMIT", "unknown")
STARTED_AT = datetime.now(timezone.utc).isoformat()

PAGE = """
<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ app_name }}</title><style>
*{box-sizing:border-box}body{margin:0;background:#fff;color:#172033;font:15px/1.5
-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
header{display:flex;justify-content:space-between;padding:18px 5%;border-bottom:1px solid #e7eaf0}
.brand{font-weight:700;font-size:19px}nav a{color:#475569;text-decoration:none;margin-left:22px}
main{max-width:1050px;margin:54px auto;padding:0 24px}.eyebrow{color:#2563eb;font-weight:700;
text-transform:uppercase;letter-spacing:.08em;font-size:12px}h1{font-size:clamp(30px,5vw,48px);
line-height:1.1;margin:12px 0}.lead{color:#64748b;font-size:18px;max-width:680px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin-top:34px}
.card{border:1px solid #e5e7eb;border-radius:14px;padding:20px}.label{color:#64748b;font-size:13px}
.value{font-size:18px;font-weight:650;overflow-wrap:anywhere}.status{display:inline-block;
background:#dcfce7;color:#166534;padding:5px 11px;border-radius:99px;font-weight:700;font-size:12px}
footer{margin-top:55px;color:#94a3b8;font-size:13px}</style></head><body>
<header><div class="brand">{{ app_name }}</div><nav><a href="/">Home</a>
<a href="/health">Health</a><a href="/api/status">API</a></nav></header>
<main><div class="eyebrow">VM-based deployment</div><h1>{{ greeting }}</h1>
<p class="lead">This Flask application runs directly on a Linux virtual machine.
Jenkins orchestrates the release, AWX launches Ansible, and systemd keeps the service running.</p>
<p><span class="status">APPLICATION RUNNING</span></p><section class="grid">
<div class="card"><div class="label">Host</div><div class="value">{{ hostname }}</div></div>
<div class="card"><div class="label">Application version</div><div class="value">{{ version }}</div></div>
<div class="card"><div class="label">Environment</div><div class="value">{{ environment }}</div></div>
<div class="card"><div class="label">Release commit</div><div class="value">{{ commit }}</div></div>
</section><footer>Health endpoint: /health · Status API: /api/status</footer></main></body></html>
"""

@app.get("/")
def home():
    return render_template_string(PAGE, app_name=APP_NAME, greeting=GREETING_MESSAGE,
        hostname=socket.gethostname(), version=APP_VERSION,
        environment=APP_ENVIRONMENT, commit=DEPLOYED_COMMIT)

@app.get("/health")
def health():
    return jsonify(status="ok", application=APP_NAME, version=APP_VERSION)

@app.get("/api/status")
def status():
    return jsonify(application=APP_NAME, version=APP_VERSION, environment=APP_ENVIRONMENT,
        hostname=socket.gethostname(), deployed_commit=DEPLOYED_COMMIT,
        started_at=STARTED_AT, server_time=datetime.now(timezone.utc).isoformat(),
        status="running")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("APP_PORT", "8000")))
