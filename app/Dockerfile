
# syntax=docker/dockerfile:1

# Build stage
FROM python:3.11-slim AS builder

ENV VIRTUAL_ENV=/opt/venv

RUN python -m venv "$VIRTUAL_ENV"

ENV PATH="$VIRTUAL_ENV/bin:$PATH"

WORKDIR /build

COPY requirements.txt .

RUN python -m pip install --no-cache-dir --upgrade \\
    pip \\
    "setuptools>=84.2.1" \\
    "wheel>=0.48.0" \\
    "jaraco.context>=6.1.2" \\
    && python -m pip install --no-cache-dir -r requirements.txt


# Runtime stage
FROM python:3.11-slim AS runtime

# Remove the vulnerable setuptools bundled in the base image.
# The application uses the patched virtual environment copied from the builder.
RUN apt-get update \\
    && apt-get upgrade -y \\
    && (python -m pip uninstall -y setuptools || true) \\
    && apt-get clean \\
    && rm -rf /var/lib/apt/lists/* \\
    && groupadd --system --gid 10001 app \\
    && useradd --system --uid 10001 --gid app --home-dir /app app

ENV VIRTUAL_ENV=/opt/venv \\
    PATH="/opt/venv/bin:$PATH" \\
    PYTHONDONTWRITEBYTECODE=1 \\
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv

COPY --chown=app:app app.py .

USER 10001:10001

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \\
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=2)" || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "--access-logfile", "-", "--error-logfile", "-", "app:app"]
