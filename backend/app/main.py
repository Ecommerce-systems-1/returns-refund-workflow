from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os
from app.database import init_db, db_session
from app.routers.returns import router

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="Returns & Refund Workflow", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(router)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/orders")
def list_orders():
    """Orders with items, flagged with any existing return (drives the create form)."""
    with db_session() as conn:
        orders = [dict(o) for o in conn.execute(
            "SELECT * FROM orders ORDER BY order_date DESC").fetchall()]
        for o in orders:
            items = conn.execute(
                """SELECT oi.*, r.id AS return_id, r.status AS return_status
                   FROM order_items oi
                   LEFT JOIN returns r ON r.order_item_id = oi.id
                   WHERE oi.order_id = ? ORDER BY oi.id""",
                (o["id"],),
            ).fetchall()
            o["items"] = [dict(i) for i in items]
        return orders

static_dir = "/app/frontend/out"
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")