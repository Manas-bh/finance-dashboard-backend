from fastapi import FastAPI

from app.db.base import Base
from app.db.session import engine

app = FastAPI(title="Finance Dashboard API")

@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "API is running"}

@app.get("/test-db")
def test_db():
    return {"db": "connected"}
