import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, text, Column, Integer, String, MetaData, Table
from common import add_observability

engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///./local.db"), pool_pre_ping=True)
meta = MetaData()
orders = Table("orders", meta,
    Column("id", Integer, primary_key=True),
    Column("item", String(100), nullable=False))


@asynccontextmanager
async def lifespan(app):
    meta.create_all(engine)
    yield


app = FastAPI(title="orders", lifespan=lifespan)
add_observability(app, "orders")


class Item(BaseModel):
    item: str = Field(min_length=1, max_length=100)


@app.get("/readyz")
def readyz():
    try:
        with engine.connect() as c:
            c.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(503, "database unavailable")
    return {"status": "ready"}


@app.get("/orders")
def list_items():
    with engine.connect() as c:
        return [dict(r._mapping) for r in c.execute(orders.select())]


@app.post("/orders", status_code=201)
def create_item(item: Item):
    with engine.begin() as c:
        new_id = c.execute(orders.insert().values(item=item.item)).inserted_primary_key[0]
    return {"id": new_id, "item": item.item}
