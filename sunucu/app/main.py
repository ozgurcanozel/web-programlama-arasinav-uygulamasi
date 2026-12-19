from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import modeller  # noqa: F401  (modeller Base.metadata'ya kaydolsun diye import edilir)
from app.rotalar import auth
from app.veritabani import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Restoran Sipariş ve Masa Rezervasyonu", lifespan=lifespan)
app.include_router(auth.router)


@app.get("/saglik")
def saglik():
    return {"durum": "ok"}
