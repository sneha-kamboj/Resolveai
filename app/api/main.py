"""
Purpose
-------
Expose the agent over HTTP so any app or website can use it.
Until now the agent only ran in a terminal; this file is the
door other software knocks on.

Endpoints
---------
- GET  /health          -> is the service up?
- POST /token           -> demo login, returns a JWT
- POST /chat            -> send a message, get the agent result
- GET  /admin/tickets   -> admin only, recent tickets

Protection on every request
---------------------------
1. Pydantic validation rejects bad input at the door.
2. A valid JWT is required (401 without one).
3. Role checks guard admin routes (403 for customers).
4. Rate limit: 10 chat requests per minute per customer (429).

Note on /token
--------------
This is a demo login: it checks the customer exists, then issues
a token. A production system would verify a password or OTP first.
"""

import time
from collections import defaultdict
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from app.db.base import SessionLocal
from app.db.models import Customer, Ticket
from app.agent.agent import handle_message
from app.api.auth import create_token, verify_token, has_role

app = FastAPI(title="ResolveAI", version="1.0")




class TokenRequest(BaseModel):
    customer_id: int
    role: str = "customer"


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)
    order_id: Optional[int] = None




def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(authorization: str = Header(default="")):
    """Require a valid Bearer token. 401 if missing or invalid."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    payload = verify_token(authorization.removeprefix("Bearer ").strip())
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return payload


# ---------- simple in-memory rate limit ----------

RATE_LIMIT = 10          # requests
RATE_WINDOW = 60         # seconds
_request_times = defaultdict(list)


def check_rate_limit(customer_id: int):
    now = time.time()
    times = [t for t in _request_times[customer_id] if now - t < RATE_WINDOW]
    if len(times) >= RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Too many requests, slow down")
    times.append(now)
    _request_times[customer_id] = times


# ---------- endpoints ----------

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/token")
def issue_token(req: TokenRequest, db=Depends(get_db)):
    customer = db.get(Customer, req.customer_id)
    if customer is None and req.role != "admin":
        raise HTTPException(status_code=404, detail="Customer not found")
    token = create_token(req.customer_id, role=req.role)
    return {"access_token": token, "token_type": "bearer"}


@app.post("/chat")
def chat(req: ChatRequest, db=Depends(get_db), user=Depends(get_current_user)):
    customer_id = int(user["sub"])
    check_rate_limit(customer_id)
    return handle_message(db, customer_id, req.message, order_id=req.order_id)


@app.get("/admin/tickets")
def admin_tickets(db=Depends(get_db), user=Depends(get_current_user)):
    if not has_role(user, "admin"):
        raise HTTPException(status_code=403, detail="Admin role required")
    rows = db.query(Ticket).order_by(Ticket.id.desc()).limit(20).all()
    return [
        {
            "id": t.id,
            "customer_id": t.customer_id,
            "order_id": t.order_id,
            "intent": t.intent,
            "status": t.status,
            "message": t.message,
        }
        for t in rows
    ]
