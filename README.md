# CheckPro Backend Service

CheckPro Backend Service is the API layer for the background checking company, CheckPro.

## Development

### Prerequisites

- Python 3.13+
- uv for dependency management
- Docker and Docker Compose (optional)

### Running Locally

1. Install dependencies:
```bash
uv sync
```

2. Run the DB migrations
```
alembic upgrade head
```

3. Run the development server:
```bash
uv run dev
```

### Running with Docker

1. Build and run with Docker Compose:
```bash
docker compose -f docker-compose.yml -f docker-compose.local.yml up --build
```

The application will be available at http://localhost:8000

Generate migrations
```
alembic revision --autogenerate -m "<migration-name>"
```
