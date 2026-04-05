from fastapi import FastAPI

from app.db.base import Base
from app.db.session import engine
from app.api.user_routes import router as user_router
from app.api.record_routes import router as record_router
from app.api.dashboard_routes import router as dashboard_router
from app.api.auth_routes import router as auth_router

app = FastAPI(title="Finance Dashboard API")

app.include_router(auth_router)
app.include_router(dashboard_router)
app.include_router(user_router)
app.include_router(record_router)

@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "API is running"}

@app.get("/test-db")
def test_db():
    return {"db": "connected"}
