import uuid
from datetime import datetime, date, timedelta
from fastapi import APIRouter, HTTPException
from app.database import db_session
from app.models import ReturnCreate, ReturnResponse
from app.state_machine import next_state
from app.refund_calc import compute_refund

router = APIRouter(prefix="/api/returns", tags=["returns"])

RETURN_WINDOW_DAYS = 30

@router.post("", status_code=201, response_model=ReturnResponse)
def create_return(payload: ReturnCreate):
    with db_session() as conn:
        order = conn.execute("SELECT * FROM orders WHERE id=?", (payload.order_id,)).fetchone()
        if not order:
            raise HTTPException(404, f"Order {payload.order_id} not found")
        item = conn.execute("SELECT * FROM order_items WHERE id=? AND order_id=?",
                            (payload.order_item_id, payload.order_id)).fetchone()
        if not item:
            raise HTTPException(404, "Order item not found for this order")
        order_date = date.fromisoformat(order["order_date"])
        if date.today() - order_date > timedelta(days=RETURN_WINDOW_DAYS):
            raise HTTPException(422, detail=f"Return window expired. Order date was {order['order_date']}.")
        existing = conn.execute(
            "SELECT id FROM returns WHERE order_item_id=?", (payload.order_item_id,)
        ).fetchone()
        if existing:
            raise HTTPException(409, "A return already exists for this item")
        refund = compute_refund(payload.reason, item["unit_price"], item["quantity"])
        ret_id = "RET-" + uuid.uuid4().hex[:8].upper()
        now = datetime.utcnow().isoformat()
        conn.execute(
            "INSERT INTO returns VALUES (?,?,?,?,?,?,?,?)",
            (ret_id, payload.order_id, payload.order_item_id,
             payload.reason, "REQUESTED", refund, now, now)
        )
        return _fetch_return(conn, ret_id)

@router.get("", response_model=list[ReturnResponse])
def list_returns():
    with db_session() as conn:
        ids = conn.execute("SELECT id FROM returns ORDER BY created_at DESC").fetchall()
        return [_fetch_return(conn, r["id"]) for r in ids]


@router.get("/{return_id}", response_model=ReturnResponse)
def get_return(return_id: str):
    with db_session() as conn:
        ret = _fetch_return(conn, return_id)
        if not ret:
            raise HTTPException(404, "Return not found")
        return ret

@router.post("/{return_id}/advance", response_model=ReturnResponse)
def advance_return(return_id: str):
    with db_session() as conn:
        row = conn.execute("SELECT * FROM returns WHERE id=?", (return_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Return not found")
        try:
            new_status = next_state(row["status"])
        except ValueError as e:
            raise HTTPException(422, detail=str(e))
        now = datetime.utcnow().isoformat()
        conn.execute("UPDATE returns SET status=?, updated_at=? WHERE id=?",
                     (new_status, now, return_id))
        conn.execute(
            "INSERT INTO return_events(return_id,from_status,to_status,occurred_at) VALUES (?,?,?,?)",
            (return_id, row["status"], new_status, now)
        )
        return _fetch_return(conn, return_id)

def _fetch_return(conn, return_id: str) -> dict:
    row = conn.execute("SELECT * FROM returns WHERE id=?", (return_id,)).fetchone()
    if not row:
        return None
    events = conn.execute(
        "SELECT * FROM return_events WHERE return_id=? ORDER BY id", (return_id,)
    ).fetchall()
    return {**dict(row), "events": [dict(e) for e in events]}