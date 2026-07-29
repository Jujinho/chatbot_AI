from app.core.config import settings
from app.main import app

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=settings.BACKEND_PORT,
        debug=settings.ENVIRONMENT == "local",
    )
