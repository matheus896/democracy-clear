import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import registry, database
from app.web.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs("session", exist_ok=True)
    registry.validate()
    database.init_db()
    yield


app = FastAPI(title="Democracia Clara", lifespan=lifespan)
app.include_router(router)
