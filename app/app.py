# ============================================================
# app/app.py — Demo Flask Application with Prometheus Metrics
# ============================================================

# ── SECTION 1: IMPORTS ──────────────────────────────────────

from flask import Flask, Response
# Flask  → the web framework. It handles incoming HTTP requests
#          and routes them to the correct Python function.
# Response → a class that lets us build a custom HTTP response
#            with specific headers (like Content-Type).

from prometheus_client import Counter, generate_latest
# prometheus_client → the official Python library for Prometheus.
# Counter       → a metric type that ONLY goes up (perfect for counting requests).
#                 It never decreases and resets to 0 when the app restarts.
# generate_latest → a function that reads all registered metrics (like our Counter)
#                   and formats them as plain text that Prometheus can parse.

import time    # Standard Python library. Used to measure how long things take.
import random  # Standard Python library. Can be used later to simulate variable load.

# ── SECTION 2: APP INITIALIZATION ───────────────────────────

app = Flask(__name__)
# Creates a new Flask web application.
# __name__ is a special Python variable that holds the name of the current file.
# Flask uses it internally to find templates and static files.

# ── SECTION 3: DEFINE PROMETHEUS METRICS ────────────────────

REQUEST_COUNT = Counter(
    'app_requests_total',       # ← Metric name: this is how it appears in Prometheus
    'Total HTTP Requests'       # ← Description: shown in Prometheus UI as help text
)
# What this creates:
#   A counter called 'app_requests_total' that starts at 0.
#   Every time we call REQUEST_COUNT.inc(), it goes up by 1.
#   This counter is automatically registered with the prometheus_client library,
#   so generate_latest() will include it in the /metrics output.
#
# Why use a Counter and not a regular Python variable?
#   A regular variable (count = 0; count += 1) is only visible inside your app.
#   A Prometheus Counter is exposed over HTTP so external tools like Prometheus
#   can read it without accessing your source code.

# ── SECTION 4: APPLICATION ROUTES ───────────────────────────

@app.route('/')
def home():
    """
    Homepage route — the main page of our demo app.

    When a user visits http://localhost:5000/, this function runs.
    It increments the request counter by 1 and returns a plain text response.
    """
    REQUEST_COUNT.inc()
    # .inc() increments the counter by 1.
    # You can also use .inc(5) to increment by 5, or .inc(0.5) for fractions.
    # Here we just do .inc() which defaults to incrementing by 1.

    return "Hello from Demo App!"
    # Returns this string as an HTTP 200 response.
    # The browser displays: Hello from Demo App!


@app.route('/metrics')
def metrics():
    """
    Metrics endpoint — THIS IS WHAT PROMETHEUS SCRAPES.

    Prometheus is configured (in prometheus.yml) to visit this URL every 5 seconds.
    It reads the plain text output and stores it in its time-series database.

    The response must:
      1. Have Content-Type: text/plain (set by mimetype='text/plain')
      2. Contain the metric data in Prometheus exposition format

    If this returns HTML or anything else, Prometheus will reject it.
    """
    return Response(
        generate_latest(),      # Serializes all metrics (including REQUEST_COUNT) to text
        mimetype='text/plain'   # Sets the HTTP Content-Type header to text/plain
    )
    # What generate_latest() produces (example output):
    #
    # # HELP app_requests_total Total HTTP Requests
    # # TYPE app_requests_total counter
    # app_requests_total 7.0
    #
    # The first line is the description (help text).
    # The second line tells Prometheus it's a counter.
    # The third line is the actual value.

# ── SECTION 5: START THE SERVER ─────────────────────────────

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
    # host='0.0.0.0' → Listen on ALL network interfaces inside the container.
    #                   Without this, Flask only listens on 127.0.0.1 (localhost
    #                   inside the container), and Docker port mapping won't work.
    #                   Think of '0.0.0.0' as "accept connections from anywhere".
    #
    # port=5000       → The port number this app listens on.
    #                   This must match:
    #                     - EXPOSE 5000 in the Dockerfile
    #                     - "5000:5000" in docker-compose.yml
    #                     - 'app:5000' in prometheus.yml