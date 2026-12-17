FROM python:3.12-slim AS base
COPY --from=ghcr.io/astral-sh/uv:0.6.5 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY src src
ENV PATH="/app/.venv/bin:$PATH" UV_LINK_MODE=copy
RUN uv sync --locked --no-dev --no-editable

FROM base AS test
COPY tests tests
RUN uv sync --locked --no-editable
CMD ["python", "-m", "pytest", "-q"]

FROM python:3.12-slim AS runtime
COPY --from=base /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH" HOME=/home/shell
RUN useradd --create-home shell
USER shell
WORKDIR /home/shell
ENTRYPOINT ["mini-shell"]
