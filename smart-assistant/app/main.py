from fastapi import FastAPI

from app.core.config import settings
from app.core.logging_config import configure_logging
from app.api.routes import router as api_router

configure_logging()
app = FastAPI(title=settings.app_name)

app.include_router(api_router)
