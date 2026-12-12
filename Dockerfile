FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY app ./app
COPY data ./data

ENV AUTH_SECRET=change-me-in-render-settings

EXPOSE 7860

CMD ["sh", "-c", "uv run python -m app.db.seed && uv run python -m app.triage.dataset && uv run python -m app.triage.train && uv run python -m app.agent.eval_agent && uv run uvicorn app.api.main:app --host 0.0.0.0 --port ${PORT:-7860}"]