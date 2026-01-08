from fastapi import FastAPI

from app.db.session import init_db
from app.api.v1.api import api_router


app = FastAPI(title="Backend App")


@app.on_event("startup")
def on_startup():
    init_db()


app.include_router(api_router)


@app.get("/")
async def root():
    return {"message": "API Backend - raíz"}
