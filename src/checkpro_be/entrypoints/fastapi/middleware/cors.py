from fastapi.middleware.cors import CORSMiddleware

from src.checkpro_be.entrypoints.fastapi.main import app

# TODO: Add origins for live servers
origins = [
    "http://localhost",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
