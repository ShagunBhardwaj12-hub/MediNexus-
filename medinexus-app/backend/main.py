"""MediNexus API (FastAPI). Run: uvicorn main:app --reload"""
import json
import logging
import os

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

import db
import engine

try:
    from anthropic import Anthropic
except ImportError:
    Anthropic = None

log = logging.getLogger("medinexus")

db.init()
app = FastAPI(title="MediNexus API")
# No CORS middleware: the frontend is served from this same server, so cross-origin access is not needed.
INDEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "index.html")


# ---------- Request models (size limits stop oversized / abusive input) ----------
class StockIn(BaseModel):
    city: str = Field(max_length=40)
    medicine: str = Field(max_length=80)
    facility: str = Field(max_length=80)
    qty: int = Field(ge=0, le=1_000_000)
    user: str = Field("pharmacist", max_length=40)


class ApproveIn(BaseModel):
    city: str = Field(max_length=40)
    medicine_id: int = Field(ge=0)
    to_id: int = Field(ge=0)
    user: str = Field("pharmacist", max_length=40)


class SimIn(BaseModel):
    city: str = Field(max_length=40)
    demand_change: float = Field(30, ge=-50, le=300)
    supplier_delay: int = Field(3, ge=0, le=30)


class ChatIn(BaseModel):
    city: str = Field(max_length=40)
    question: str = Field(min_length=1, max_length=500)


class LoginIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    email: str = Field(min_length=3, max_length=100)


def rows_or_404(city):
    R = engine.build_rows(city)
    if not R:
        raise HTTPException(404, "Unknown city")
    return R


@app.get("/")
def home():
    """Serve the single-page frontend."""
    return FileResponse(INDEX)


@app.get("/script.css")
def css():
    """Serve the stylesheet that index.html links to."""
    return FileResponse(os.path.join(os.path.dirname(INDEX), "script.css"), media_type="text/css")


@app.get("/api/health")
def health():
    return {"ok": True, "ai": bool(Anthropic and os.getenv("ANTHROPIC_API_KEY"))}


@app.get("/api/inventory")
def inventory(city: str = "Gurugram"):
    """Stock, daily use and expiry per medicine, one value per facility."""
    R = rows_or_404(city)
    first = R[0]["medicine_id"]
    meds, order = {}, []
    for r in R:
        if r["medicine_id"] not in meds:
            meds[r["medicine_id"]] = dict(n=r["medicine"], s=[], u=[], e=[], x=[], l=r["lead_base"], c=r["cost"])
            order.append(r["medicine_id"])
        m = meds[r["medicine_id"]]
        m["s"].append(r["stock"])
        m["u"].append(round(r["daily"], 2))
        m["e"].append(r["expiry_w"])
        m["x"].append(r["units_at_risk"])
    return dict(
        fc=[r["facility"] for r in R if r["medicine_id"] == first],
        fs=[r["short"] for r in R if r["medicine_id"] == first],
        m=[meds[i] for i in order],
    )


@app.post("/api/stock")
def set_stock(b: StockIn):
    """Set the total stock of one medicine at one facility (adjusts batches, logs to audit)."""
    with db.get() as c:
        f = c.execute("SELECT id FROM facilities WHERE city=? AND name=?", (b.city, b.facility)).fetchone()
        m = c.execute("SELECT id FROM medicines WHERE city=? AND name=?", (b.city, b.medicine)).fetchone()
        if not f or not m:
            raise HTTPException(404, "Unknown facility or medicine")
        cur = c.execute("SELECT COALESCE(SUM(qty),0) FROM batches WHERE facility_id=? AND medicine_id=?", (f[0], m[0])).fetchone()[0]
        diff = max(0, b.qty) - cur
        for r in c.execute("SELECT id,qty FROM batches WHERE facility_id=? AND medicine_id=? ORDER BY expiry DESC", (f[0], m[0])).fetchall():
            if diff == 0:
                break
            step = diff if diff > 0 else -min(-diff, r["qty"])
            c.execute("UPDATE batches SET qty=qty+? WHERE id=?", (step, r["id"]))
            diff -= step
            if diff > 0:
                break
        if diff > 0:  # no batch yet: create one
            c.execute("INSERT INTO batches(facility_id,medicine_id,batch_no,qty,expiry) VALUES(?,?,?,?,date('now','+180 day'))", (f[0], m[0], "MANUAL", diff))
        db.audit(c, b.user, "STOCK_UPDATED", f"{b.medicine} at {b.facility}: {cur} -> {b.qty}")
    return {"ok": True}


@app.get("/api/forecast")
def forecast(city: str = "Gurugram"):
    return [engine.public(r) for r in rows_or_404(city)]


@app.get("/api/expiry")
def expiry(city: str = "Gurugram"):
    """Batch-level expiry risk: units that the forecast says will not be used before the batch expires."""
    return [dict(facility=r["short"], medicine=r["medicine"], batch_no=b["batch_no"], qty=b["qty"], days=b["days"], units_at_risk=b["at_risk"], value_at_risk=round(b["at_risk"] * r["cost"]))
            for r in rows_or_404(city) for b in r["batches"]]


@app.get("/api/transfers/proposals")
def proposals(city: str = "Gurugram"):
    return engine.proposals(city)


@app.post("/api/transfers/approve")
def approve(b: ApproveIn):
    """Human approval step: the transfer is re-validated on the server before stock moves."""
    try:
        return engine.apply_transfer(b.city, b.medicine_id, b.to_id, b.user)
    except ValueError as e:
        raise HTTPException(409, str(e))


@app.get("/api/transfers")
def transfers():
    with db.get() as c:
        return [dict(r) for r in c.execute("""SELECT t.id,t.qty,t.status,t.approved_by,t.created_at,m.name medicine,f1.short from_f,f2.short to_f FROM transfers t
            JOIN medicines m ON m.id=t.medicine_id JOIN facilities f1 ON f1.id=t.from_id JOIN facilities f2 ON f2.id=t.to_id ORDER BY t.id DESC LIMIT 20""")]


@app.get("/api/insights")
def insights(city: str = "Gurugram"):
    return engine.insights(city)


@app.post("/api/simulate")
def simulate(b: SimIn):
    return engine.simulate(b.city, 1 + b.demand_change / 100, b.supplier_delay)


@app.get("/api/audit")
def audit_log():
    """Latest 50 actions. Emails are never written to the audit log."""
    with db.get() as c:
        return [dict(r) for r in c.execute("SELECT ts,user,action,detail FROM audit_log ORDER BY id DESC LIMIT 50")]


@app.post("/api/login")
def login(b: LoginIn):
    """Demo profile only (no real authentication)."""
    if "@" not in b.email:
        raise HTTPException(422, "Invalid email")
    with db.get() as c:
        c.execute("INSERT OR IGNORE INTO users(name,email,role,created_at) VALUES(?,?,?,datetime('now'))", (b.name, b.email, "pharmacist"))
        db.audit(c, b.name, "LOGIN", "")  # do not expose the email in the public audit log
    return {"ok": True}


# Patient endpoints (GET/PUT /api/patients) were removed on purpose:
# patient records stay in the browser only, so no personal data is stored on the public server.


@app.post("/api/reset")
def reset(city: str = "Gurugram"):
    with db.get() as c:
        db.seed_city(c, city)
        db.audit(c, "system", "RESET", city)
    return {"ok": True}


# ---------- AI assistant: Claude answers from live inventory data. The API key stays on the server. ----------
SYSTEM = ("You are NexusAI, the assistant of MediNexus, a medicine supply intelligence platform. Answer ONLY from the DATA given, quote the actual numbers, "
          "and keep answers under 120 words. Explain why a shortage happens and which action reduces it. No clinical advice.")


def context(city):
    R = engine.build_rows(city)
    risky = sorted((r for r in R if r["risk"] != "Healthy"), key=lambda r: r["days_left"])[:10]
    return dict(city=city,
                at_risk=[{k: round(r[k], 1) if isinstance(r[k], float) else r[k] for k in ("short", "medicine", "stock", "daily", "days_left", "days_pess", "lead", "safety", "risk")} for r in risky],
                transfers=[{k: p.get(k) for k in ("medicine", "from", "to", "qty", "status", "transit_hours", "explanation")} for p in engine.proposals(city, rows=R)],
                expiring_batches=[dict(facility=r["short"], medicine=r["medicine"], batch=b["batch_no"], days=b["days"], units_at_risk=b["at_risk"]) for r in R for b in r["batches"] if b["at_risk"] > 0])


def rules_answer(q, ctx):
    q = q.lower()
    if "transfer" in q or "redistribut" in q:
        t = [f"{p['qty']} x {p['medicine']}: {p['from']} to {p['to']} ({p['transit_hours']} h)" for p in ctx["transfers"] if p["status"] == "Feasible"]
        return "Recommended transfers:\n" + "\n".join("• " + x for x in t) if t else "No feasible transfers right now."
    if "expir" in q:
        e = [f"{x['medicine']} at {x['facility']}: {x['units_at_risk']} units in batch {x['batch']} (expires in {x['days']} days)" for x in ctx["expiring_batches"]]
        return "Units likely to expire unused:\n" + "\n".join("• " + x for x in e) if e else "No batch is at expiry risk."
    r = [f"{x['medicine']} at {x['short']}: {x['days_left']} days left (worst case {x['days_pess']}), lead time {x['lead']} days, {x['risk']}" for x in ctx["at_risk"]]
    return "Shortage risks:\n" + "\n".join("• " + x for x in r) if r else "All stock is healthy."


@app.post("/api/chat")
def chat(b: ChatIn):
    ctx = context(b.city)
    key = os.getenv("ANTHROPIC_API_KEY")
    if Anthropic and key:
        try:
            r = Anthropic(api_key=key).messages.create(
                model=os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5"), max_tokens=500, system=SYSTEM,
                messages=[{"role": "user", "content": f"DATA:\n{json.dumps(ctx)}\n\nQUESTION: {b.question}"}])
            return {"answer": r.content[0].text, "source": "claude"}
        except Exception:
            log.exception("Claude call failed, using rules engine")
    return {"answer": rules_answer(b.question, ctx), "source": "rules"}
