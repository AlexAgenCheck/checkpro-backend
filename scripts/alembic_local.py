#!/usr/bin/env python3
"""
Helper script to run Alembic commands locally against Docker PostgreSQL.

This script sets the correct DATABASE_URL to connect to the PostgreSQL
database running in Docker from the host machine.

Usage:
    python scripts/alembic_local.py revision --autogenerate -m "Your migration message"
    python scripts/alembic_local.py upgrade head
    python scripts/alembic_local.py downgrade -1
"""

import os
import subprocess
import sys


def main():
    # Set the DATABASE_URL to connect to PostgreSQL in Docker from host
    local_db_url = "postgresql+asyncpg://checkpro:abc123@localhost:54321/checkpro"

    # Set the environment variable
    env = os.environ.copy()
    env["DATABASE_URL"] = local_db_url

    # Build the alembic command
    alembic_cmd = ["alembic"] + sys.argv[1:]

    print(f"Running: {' '.join(alembic_cmd)}")
    print(f"Using DATABASE_URL: {local_db_url}")

    # Execute the alembic command
    result = subprocess.run(alembic_cmd, env=env)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
