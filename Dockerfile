# AgentHire Broker — all five agents via run_all.py (Bureau mode).
# Standalone per-agent services are defined in docker-compose.yml,
# which overrides the command per service.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    AGENT_PORT=8000

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY agents/ ./agents/
COPY shared/ ./shared/
COPY demo/ ./demo/
COPY run_all.py ./

# Run as a non-root user. Agent seeds come from the environment
# (see .env.example); no secrets are baked into this image.
RUN useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000 8001 8002 8003 8004

# TCP-connect healthcheck against the agent port for this container.
# AGENT_PORT is set per service in docker-compose.yml (8000-8004);
# it defaults to the Bureau/broker port, 8000.
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import os, socket; socket.create_connection(('127.0.0.1', int(os.environ.get('AGENT_PORT', '8000'))), 5).close()"

CMD ["python", "run_all.py"]
