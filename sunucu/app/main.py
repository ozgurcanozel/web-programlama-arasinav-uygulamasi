from fastapi import FastAPI

app = FastAPI(title="Restoran Sipariş ve Masa Rezervasyonu")


@app.get("/saglik")
def saglik():
    return {"durum": "ok"}
