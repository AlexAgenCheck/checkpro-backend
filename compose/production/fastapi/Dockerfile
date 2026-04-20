# define an alias for the specific python version used in this file.
FROM docker.io/python:3.13.5-slim-bookworm AS python

# Python build stage
FROM python AS python-build-stage

ARG BUILD_ENVIRONMENT=production

# Install apt packages
RUN apt-get update && \
    apt-get install --no-install-recommends -y \
        # dependencies for building Python packages
        build-essential \
        # psycopg dependencies
        libpq-dev && \
    rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

ARG APP_HOME=/app

ENV PYTHONUNBUFFERED 1
ENV PYTHONDONTWRITEBYTECODE 1
ENV BUILD_ENV ${BUILD_ENVIRONMENT}

# Set working directory
WORKDIR ${APP_HOME}

RUN addgroup --system fastapi && \
    adduser --system --ingroup fastapi fastapi

# Install required system dependencies
RUN apt-get update && apt-get install --no-install-recommends -y \
    # psycopg dependencies
    libpq-dev \
    # cleaning up unused files
    && apt-get purge -y --auto-remove -o APT::AutoRemove::RecommendsImportant=false \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY pyproject.toml uv.lock README.md ./

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    VIRTUAL_ENV=/app/.venv

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev

# Python 'run' stage
FROM python AS python-run-stage

# Recreate the fastapi group and user for this stage
RUN addgroup --system fastapi && \
    adduser --system --ingroup fastapi fastapi

WORKDIR ${APP_HOME}

# Set environment variables for the virtual environment
ENV VIRTUAL_ENV=/app/.venv \
    PATH="/app/.venv/bin:$PATH"

# Copy the virtual environment from build stage
COPY --from=python-build-stage ${VIRTUAL_ENV} ${VIRTUAL_ENV}

# Copy source code and migrations
COPY src ./src
COPY alembic.ini ./
COPY alembic ./alembic


# Copy only the necessary files from python-build-stage
COPY --from=python-build-stage /usr/local/lib/python3.13/site-packages /usr/local/lib/python3.13/site-packages
COPY --from=python-build-stage /usr/local/bin /usr/local/bin

# Set environment variables
ENV PYTHONPATH=/app/src
ENV PORT=5000

# Install curl for healthcheck
RUN apt-get update && \
    apt-get install -y --no-install-recommends curl && \
    rm -rf /var/lib/apt/lists/*

# Run the app as the fastapi user rather than root for improved security
USER fastapi

COPY --chown=fastapi:fastapi ./compose/production/fastapi/start /start
RUN chmod +x /start
