from fastapi import FastAPI
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.routes import router as api_router
from app.api.v1.logs import router as api_router_logs
from app.db.session import init_db
from app.utils.logging import setup_logging
from app.core.security import create_access_token

setup_logging()

app = FastAPI(title="Асинхронный REST API-сервис обработки данных на FastAPI", version="0.1.0")

# CORS for dev; production restrict origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.APP_ENV == "dev" else [settings.ALLOWED_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    await init_db()
    # init other clients if needed


app.include_router(api_router, prefix="/api/v1")
app.include_router(api_router_logs, prefix="/logs", tags=["RequestLog"])

user_id = "Dias"
token = create_access_token(user_id)
print(token)