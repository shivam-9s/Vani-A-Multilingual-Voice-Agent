"""Account endpoints are separate from anonymous chat. No model can issue a write."""
import hashlib
import os
import secrets
from threading import BoundedSemaphore
from typing import Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field, SecretStr

router = APIRouter(prefix="/support", tags=["Account support"])
login_slots = BoundedSemaphore(1)


def database():
    url = os.getenv("VANI_DATABASE_URL")
    if not url:
        raise HTTPException(503, "Account service is offline")
    import psycopg
    from psycopg.rows import dict_row
    try:
        with psycopg.connect(url, row_factory=dict_row, connect_timeout=12,
                             prepare_threshold=None) as db:
            db.execute("SET LOCAL statement_timeout = '5s'")
            yield db
    except psycopg.Error as exc:
        import logging
        logging.getLogger("vani.database").warning("Database unavailable (%s / %s)",type(exc).__name__,exc.sqlstate)
        raise HTTPException(503, "Account service temporarily unavailable") from None


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


class Credentials(BaseModel):
    username: str = Field(pattern=r"^[a-z0-9_.-]{3,48}$")
    password: SecretStr = Field(min_length=12, max_length=128)


@router.post("/login")
def login(data: Credentials, db=Depends(database)):
    from argon2 import PasswordHasher
    from argon2.exceptions import VerificationError
    if not login_slots.acquire(False):
        raise HTTPException(429, "Try again shortly")
    try:
        hasher = PasswordHasher(memory_cost=19456, time_cost=2, parallelism=1)
        row = db.execute("SELECT id,staff,password_hash FROM vani_accounts WHERE username=%s AND active",
                         (data.username,)).fetchone()
        password = data.password.get_secret_value()
        if not row:
            hasher.hash(password)
            raise HTTPException(401, "Invalid credentials")
        try:
            hasher.verify(row["password_hash"], password)
        except VerificationError:
            raise HTTPException(401, "Invalid credentials") from None
        token = secrets.token_urlsafe(32)
        db.execute("DELETE FROM vani_tokens WHERE expires<=now()")
        db.execute("INSERT INTO vani_tokens(digest,account) VALUES (%s,%s)", (digest(token),row["id"]))
        return {"token":token,"staff":row["staff"],"expires_in":1800}
    finally:
        login_slots.release()


def account(authorization: str = Header(""), db=Depends(database)):
    if authorization.startswith("Bearer "):
        key = digest(authorization[7:])
        row = db.execute("""SELECT a.id,a.staff,t.digest FROM vani_accounts a
            JOIN vani_tokens t ON a.id=t.account WHERE t.digest=%s AND t.expires>now() AND a.active""",
                         (key,)).fetchone()
        if row:
            return row
    raise HTTPException(401, "Sign in required")


def staff(user=Depends(account)):
    if not user["staff"]:
        raise HTTPException(403,"Staff only")
    return user


def audit(db, user, event, target):
    db.execute("INSERT INTO vani_events(actor,action,target) VALUES (%s,%s,%s)",(user["id"],event,str(target)))


@router.post("/logout")
def logout(user=Depends(account), db=Depends(database)):
    db.execute("DELETE FROM vani_tokens WHERE digest=%s",(user["digest"],))
    return {"signed_out":True}


@router.get("/orders")
def orders(user=Depends(account), db=Depends(database), order_id: str | None = None):
    if order_id:
        return db.execute("SELECT id,status,updated FROM vani_orders WHERE account=%s AND id=%s",
                          (user["id"], order_id.strip())).fetchall()
    return db.execute("SELECT id,status,updated FROM vani_orders WHERE account=%s ORDER BY updated DESC LIMIT 100",
                      (user["id"],)).fetchall()


class Confirm(BaseModel):
    confirm_order_id: str = Field(max_length=64)


@router.post("/orders/{order_id}/cancel")
def cancel(order_id: str, data: Confirm, user=Depends(account), db=Depends(database)):
    if data.confirm_order_id != order_id:
        raise HTTPException(422,"Confirm the exact order ID")
    row = db.execute("""UPDATE vani_orders SET status='cancelled',updated=now()
        WHERE id=%s AND account=%s AND status='processing' RETURNING id,status""",(order_id,user["id"])).fetchone()
    if not row:
        raise HTTPException(409,"Order unavailable for cancellation")
    audit(db,user,"cancel",order_id)
    return row


class Case(BaseModel):
    kind: Literal["human","refund","complaint"]
    order_id: str | None = Field(None,max_length=64)
    message: str = Field(min_length=3,max_length=1000)


@router.post("/cases",status_code=201)
def submit(data: Case, user=Depends(account), db=Depends(database)):
    if len(data.message.strip())<3:
        raise HTTPException(422,"Explain the issue")
    if data.order_id is not None or data.kind=="refund":
        order = db.execute("SELECT status FROM vani_orders WHERE id=%s AND account=%s FOR UPDATE",
                           (data.order_id,user["id"])).fetchone()
        if not order or (data.kind=="refund" and order["status"] not in ("delivered","cancelled")):
            raise HTTPException(409,"Order unavailable for this request")
    row = db.execute("""INSERT INTO vani_cases(id,account,kind,order_id,message) VALUES (%s,%s,%s,%s,%s)
        ON CONFLICT DO NOTHING RETURNING id,state""",
        (uuid4(),user["id"],data.kind,data.order_id,data.message.strip())).fetchone()
    if not row:
        raise HTTPException(409,"Refund review already requested")
    audit(db,user,data.kind,row["id"])
    return row


@router.get("/cases")
def cases(user=Depends(account),db=Depends(database)):
    return db.execute("""SELECT id,kind,order_id,message,state,reply,created FROM vani_cases
        WHERE account=%s OR (%s AND state!='closed') ORDER BY created DESC LIMIT 100""",
        (user["id"],user["staff"])).fetchall()


class Resolution(BaseModel):
    reply: str | None = Field(None,min_length=3,max_length=1000)


@router.post("/cases/{case_id}")
def handle(case_id: UUID, data: Resolution, user=Depends(staff), db=Depends(database)):
    if data.reply is None:
        row = db.execute("""UPDATE vani_cases SET state='assigned',agent=%s
            WHERE id=%s AND state='open' RETURNING state""",(user["id"],case_id)).fetchone()
    else:
        row = db.execute("""UPDATE vani_cases SET state='closed',reply=%s
            WHERE id=%s AND agent=%s AND state='assigned' RETURNING state""",
            (data.reply,case_id,user["id"])).fetchone()
    if not row:
        raise HTTPException(409,"Case state changed or unavailable")
    audit(db,user,row["state"],case_id)
    return row


@router.get("/analytics")
def analytics(user=Depends(staff),db=Depends(database)):
    from backend.middleware.logger import snapshot
    return {"requests":snapshot(), "cases":db.execute(
        "SELECT kind,state,count(*) AS total FROM vani_cases GROUP BY kind,state").fetchall()}
