# these will speed up builds, for docker-compose >= 1.25
export COMPOSE_DOCKER_CLI_BUILD=1
export DOCKER_BUILDKIT=1

up-d:
	docker compose -f docker-compose.local.yml up --build -d

up:
	docker compose -f docker-compose.local.yml up --build

down:
	docker compose -f docker-compose.local.yml down --remove-orphans

tests:
	docker compose -f docker-compose.testing.yml up --build --rm --no-deps --entrypoint=pytest fastapi /tests/unit /tests/integration /tests/e2e

unit-tests:
	docker compose -f docker-compose.testing.yml up --build --rm --no-deps --entrypoint=pytest fastapi /tests/unit

integration-tests:
	docker compose -f docker-compose.testing.yml up --build --rm --no-deps --entrypoint=pytest fastapi /tests/integration

e2e-tests:
	docker compose -f docker-compose.testing.yml up --build --rm --no-deps --entrypoint=pytest fastapi /tests/e2e

services-up:
	docker compose -f docker-compose.services.yml up -d

services-down:
	docker compose -f docker-compose.services.yml down --remove-orphans
