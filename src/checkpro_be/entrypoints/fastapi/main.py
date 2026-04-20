from pathlib import Path

import sentry_sdk

from fastapi import FastAPI
from src.checkpro_be.configs import get_settings
from src.checkpro_be.entrypoints.fastapi.middleware.security_headers import (
    SecurityHeadersMiddleware,
)
from src.checkpro_be.entrypoints.fastapi.routes.example_views import example_views_router
from src.checkpro_be.utils import logger


if get_settings().ENV not in ["local", "testing"]:
    sentry_sdk.init(
        dsn=get_settings().SENTRY_DNS,
        # Add data like request headers and IP for users,
        # see https://docs.sentry.io/platforms/python/data-management/data-collected/ for more info
        send_default_pii=True,
        environment=get_settings().ENV,
        traces_sample_rate=1.0,
    )

app = FastAPI()


# TODO: Enable CSP (Content-Security-Policy): https://securityheaders.com/
app.add_middleware(SecurityHeadersMiddleware, csp=False)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


app.include_router(example_views_router)
