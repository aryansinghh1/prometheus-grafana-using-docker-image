# ============================================================
# app/Dockerfile — Container build instructions for the Demo App
# ============================================================

# ── INSTRUCTION 1: BASE IMAGE ───────────────────────────────
FROM python:3.9-slim
# FROM tells Docker: "start building from this existing image".
# 'python:3.9-slim' means:
#   - Use the official Python image
#   - Version 3.9 of Python
#   - 'slim' variant → stripped-down version with only Python and essentials
#                       (~45 MB vs ~300 MB for the full python:3.9 image)
#
# Why slim? Smaller image = faster to download, faster to start, smaller attack surface.
# The full Python image includes compilers, man pages, and tools we don't need.

# ── INSTRUCTION 2: WORKING DIRECTORY ────────────────────────
WORKDIR /app
# Sets the default working directory for all following instructions.
# All COPY, RUN, and CMD commands will use /app as their base path.
# If /app doesn't exist, Docker creates it automatically.
# Equivalent to: mkdir -p /app && cd /app

# ── INSTRUCTION 3: COPY ALL FILES ───────────────────────────
COPY . .
# COPY <source> <destination>
# First  '.'  → everything in the build context (the app/ folder on your machine)
# Second '.'  → the current WORKDIR inside the container (/app)
#
# So this copies:
#   app/app.py        → /app/app.py   (inside the container)
#   app/Dockerfile    → /app/Dockerfile
#
# Best Practice Note:
#   In production, you'd split this into two COPY steps:
#     COPY requirements.txt .      ← copy requirements first
#     RUN pip install ...          ← install dependencies (cached layer)
#     COPY . .                     ← copy app code last
#   This way, Docker only re-runs pip install when requirements change,
#   making rebuilds much faster. For this simple lab, one COPY is fine.

# ── INSTRUCTION 4: INSTALL DEPENDENCIES ─────────────────────
RUN pip install flask prometheus_client
# RUN executes a shell command during the image BUILD process (not at runtime).
# This installs two Python packages inside the container:
#
#   flask            → the web framework for our app
#   prometheus_client → the library that provides Counter, generate_latest, etc.
#
# After this instruction runs, these packages are permanently baked into the image.
# You do NOT need Python or pip on your Windows machine — everything happens inside Docker.

# ── INSTRUCTION 5: START COMMAND ────────────────────────────
CMD ["python", "app.py"]
# CMD defines the default command that runs when the container STARTS.
# (As opposed to RUN, which runs at build time.)
#
# ["python", "app.py"] is the exec form (preferred over shell form "python app.py")
# because it runs directly as a process — no shell wrapper means faster startup
# and Docker can properly send signals (like Ctrl+C) to stop the process.
#
# This runs: python /app/app.py
# Which starts the Flask server on host 0.0.0.0, port 5000.