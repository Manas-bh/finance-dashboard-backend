from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI

from fastapi.responses import JSONResponse
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi import HTTPException

from app.db.base import Base
from app.db.session import engine
from app.api.user_routes import router as user_router
from app.api.record_routes import router as record_router
from app.api.dashboard_routes import router as dashboard_router
from app.api.auth_routes import router as auth_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Finance Dashboard API", lifespan=lifespan)
logger = logging.getLogger(__name__)

app.include_router(auth_router)
app.include_router(dashboard_router)
app.include_router(user_router)
app.include_router(record_router)

# Handle HTTPException
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code
        },
    )

# Handle Validation Errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation error",
            "details": exc.errors(),
            "status_code": 422
        },
    )

# Catch-all (VERY IMPORTANT)
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "status_code": 500
        },
    )

@app.get("/")
def root():
    return {"message": "API is running"}

@app.get("/test-db")
def test_db():
    return {"db": "connected"}
