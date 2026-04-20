import uvicorn


def run():
    """Run the development server."""
    uvicorn.run(
        "src.checkpro.entrypoints.fastapi.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
