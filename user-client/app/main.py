from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from app.core.config import settings
from app.core.logging_config import configure_logging
from app.db.session import init_db
from app.api import auth, users, applications, assistant_proxy, internal

configure_logging()
app = FastAPI(title=settings.app_name)


@app.on_event("startup")
async def on_startup() -> None:
    await init_db()


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(applications.router)
app.include_router(assistant_proxy.router)
app.include_router(internal.router)

# Static UI
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/", include_in_schema=False)
async def root():
    # default to login page
    return RedirectResponse(url="/static/login.html")


@app.get("/login", include_in_schema=False)
async def login_page():
    return RedirectResponse(url="/static/login.html")


@app.get("/register", include_in_schema=False)
async def register_page():
    return RedirectResponse(url="/static/register.html")


@app.get("/dashboard", include_in_schema=False)
async def dashboard_page():
    return RedirectResponse(url="/static/index.html")


@app.get("/application", include_in_schema=False)
async def application_page():
    # application id is passed as query param, e.g. /application?id=1
    return RedirectResponse(url="/static/application_form.html")