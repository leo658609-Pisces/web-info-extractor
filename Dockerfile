FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /uvx /bin/
WORKDIR /app
ENV UV_PYTHON_DOWNLOADS=never UV_HTTP_TIMEOUT=120
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --group dev --no-install-project --no-cache
COPY src/ ./src/
COPY tests/ ./tests/
RUN uv sync --locked --group dev --no-cache
CMD ["uv", "run", "--no-sync", "pytest", "-q"]
