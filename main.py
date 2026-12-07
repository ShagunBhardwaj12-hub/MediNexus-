# # """MediNexus API (FastAPI). Run: uvicorn main:app --reload"""
# # import json, os
# # from fastapi import FastAPI, HTTPException
# # from fastapi.middleware.cors import CORSMiddleware
# # from fastapi.responses import FileResponse
# # from pydantic import BaseModel
# # import db, engine

# # try:
# #     from anthropic import Anthropic
# # except ImportError:
# #     Anthropic = None

# # db.init()
# # app = FastAPI(title="MediNexus API")
# # app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
# # INDEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "index.html")


# # class StockIn(BaseModel):
# #     city: str; medicine: str; facility: str; qty: int; user: str = "pharmacist"
# # class ApproveIn(BaseModel):
# #     city: str; medicine_id: int; to_id: int; user: str = "pharmacist"
# # class SimIn(BaseModel):
# #     city: str; demand_change: float = 30; supplier_delay: int = 3
# # class ChatIn(BaseModel):
# #     city: str; question: str
# # class LoginIn(BaseModel):
# #     name: str; email: str


# # def rows_or_404(city):
# #     R = engine.build_rows(city)
# #     if not R:
# #         raise HTTPException(404, "Unknown city")
# #     return R


# # @app.get("/")
# # def home():
# #     return FileResponse(INDEX)

# # @app.get("/api/health")
# # def health():
# #     return {"ok": True, "ai": bool(Anthropic and os.getenv("ANTHROPIC_API_KEY"))}

# # @app.get("/api/inventory")
# # def inventory(city: str = "Gurugram"):
# #     R = rows_or_404(city)
# #     first = R[0]["medicine_id"]
# #     meds, order = {}, []
# #     for r in R:
# #         if r["medicine_id"] not in meds:
# #             meds[r["medicine_id"]] = dict(n=r["medicine"], s=[], u=[], e=[], x=[], l=r["lead_base"], c=r["cost"]); order.append(r["medicine_id"])
# #         m = meds[r["medicine_id"]]
# #         m["s"].append(r["stock"]); m["u"].append(round(r["daily"], 2)); m["e"].append(r["expiry_w"]); m["x"].append(r["units_at_risk"])
# #     return dict(fc=[r["facility"] for r in R if r["medicine_id"] == first], fs=[r["short"] for r in R if r["medicine_id"] == first], m=[meds[i] for i in order])

# # @app.post("/api/stock")
# # def set_stock(b: StockIn):
# #     with db.get() as c:
# #         f = c.execute("SELECT id FROM facilities WHERE city=? AND name=?", (b.city, b.facility)).fetchone()
# #         m = c.execute("SELECT id FROM medicines WHERE city=? AND name=?", (b.city, b.medicine)).fetchone()
# #         if not f or not m:
# #             raise HTTPException(404, "Unknown facility or medicine")
# #         cur = c.execute("SELECT COALESCE(SUM(qty),0) FROM batches WHERE facility_id=? AND medicine_id=?", (f[0], m[0])).fetchone()[0]
# #         diff = max(0, b.qty) - cur
# #         for r in c.execute("SELECT id,qty FROM batches WHERE facility_id=? AND medicine_id=? ORDER BY expiry DESC", (f[0], m[0])).fetchall():
# #             if diff == 0: break
# #             step = diff if diff > 0 else -min(-diff, r["qty"])
# #             c.execute("UPDATE batches SET qty=qty+? WHERE id=?", (step, r["id"])); diff -= step
# #             if diff > 0: break
# #         if diff > 0:  # no batch yet: create one
# #             c.execute("INSERT INTO batches(facility_id,medicine_id,batch_no,qty,expiry) VALUES(?,?,?,?,date('now','+180 day'))", (f[0], m[0], 'MANUAL', diff))
# #         db.audit(c, b.user, "STOCK_UPDATED", f"{b.medicine} at {b.facility}: {cur} -> {b.qty}")
# #     return {"ok": True}

# # @app.get("/api/forecast")
# # def forecast(city: str = "Gurugram"):
# #     return [engine.public(r) for r in rows_or_404(city)]

# # @app.get("/api/expiry")
# # def expiry(city: str = "Gurugram"):
# #     """Batch-level expiry risk: units that the forecast says will not be used before the batch expires."""
# #     return [dict(facility=r["short"], medicine=r["medicine"], batch_no=b["batch_no"], qty=b["qty"], days=b["days"], units_at_risk=b["at_risk"], value_at_risk=round(b["at_risk"] * r["cost"]))
# #             for r in rows_or_404(city) for b in r["batches"]]

# # @app.get("/api/transfers/proposals")
# # def proposals(city: str = "Gurugram"):
# #     return engine.proposals(city)

# # @app.post("/api/transfers/approve")
# # def approve(b: ApproveIn):
# #     try:
# #         return engine.apply_transfer(b.city, b.medicine_id, b.to_id, b.user)
# #     except ValueError as e:
# #         raise HTTPException(409, str(e))

# # @app.get("/api/transfers")
# # def transfers():
# #     with db.get() as c:
# #         return [dict(r) for r in c.execute("""SELECT t.id,t.qty,t.status,t.approved_by,t.created_at,m.name medicine,f1.short from_f,f2.short to_f FROM transfers t
# #             JOIN medicines m ON m.id=t.medicine_id JOIN facilities f1 ON f1.id=t.from_id JOIN facilities f2 ON f2.id=t.to_id ORDER BY t.id DESC LIMIT 20""")]

# # @app.get("/api/insights")
# # def insights(city: str = "Gurugram"):
# #     return engine.insights(city)

# # @app.post("/api/simulate")
# # def simulate(b: SimIn):
# #     return engine.simulate(b.city, 1 + b.demand_change / 100, b.supplier_delay)

# # @app.get("/api/audit")
# # def audit_log():
# #     with db.get() as c:
# #         return [dict(r) for r in c.execute("SELECT ts,user,action,detail FROM audit_log ORDER BY id DESC LIMIT 50")]

# # @app.post("/api/login")
# # def login(b: LoginIn):
# #     with db.get() as c:
# #         c.execute("INSERT OR IGNORE INTO users(name,email,role,created_at) VALUES(?,?,?,datetime('now'))", (b.name, b.email, "pharmacist"))
# #         db.audit(c, b.name, "LOGIN", b.email)
# #     return {"ok": True}

# # @app.get("/api/patients")
# # def get_patients():
# #     with db.get() as c:
# #         return [json.loads(r[0]) for r in c.execute("SELECT data FROM patients ORDER BY id")]

# # @app.put("/api/patients")
# # def put_patients(items: list[dict]):
# #     with db.get() as c:
# #         c.execute("DELETE FROM patients")
# #         c.executemany("INSERT INTO patients(data) VALUES(?)", [(json.dumps(i),) for i in items])
# #     return {"ok": True}

# # @app.post("/api/reset")
# # def reset(city: str = "Gurugram"):
# #     with db.get() as c:
# #         db.seed_city(c, city); db.audit(c, "system", "RESET", city)
# #     return {"ok": True}


# # # ---------- AI assistant: Claude answers from live inventory data. The API key stays on the server. ----------
# # SYSTEM = ("You are NexusAI, the assistant of MediNexus, a medicine supply intelligence platform. Answer ONLY from the DATA given, quote the actual numbers, "
# #           "and keep answers under 120 words. Explain why a shortage happens and which action reduces it. No clinical advice.")

# # def context(city):
# #     R = engine.build_rows(city)
# #     risky = sorted((r for r in R if r["risk"] != "Healthy"), key=lambda r: r["days_left"])[:10]
# #     return dict(city=city,
# #                 at_risk=[{k: round(r[k], 1) if isinstance(r[k], float) else r[k] for k in ("short", "medicine", "stock", "daily", "days_left", "days_pess", "lead", "safety", "risk")} for r in risky],
# #                 transfers=[{k: p.get(k) for k in ("medicine", "from", "to", "qty", "status", "transit_hours", "explanation")} for p in engine.proposals(city, rows=R)],
# #                 expiring_batches=[dict(facility=r["short"], medicine=r["medicine"], batch=b["batch_no"], days=b["days"], units_at_risk=b["at_risk"]) for r in R for b in r["batches"] if b["at_risk"] > 0])

# # def rules_answer(q, ctx):
# #     q = q.lower()
# #     if "transfer" in q or "redistribut" in q:
# #         t = [f"{p['qty']} x {p['medicine']}: {p['from']} to {p['to']} ({p['transit_hours']} h)" for p in ctx["transfers"] if p["status"] == "Feasible"]
# #         return "Recommended transfers:\n" + "\n".join("• " + x for x in t) if t else "No feasible transfers right now."
# #     if "expir" in q:
# #         e = [f"{x['medicine']} at {x['facility']}: {x['units_at_risk']} units in batch {x['batch']} (expires in {x['days']} days)" for x in ctx["expiring_batches"]]
# #         return "Units likely to expire unused:\n" + "\n".join("• " + x for x in e) if e else "No batch is at expiry risk."
# #     r = [f"{x['medicine']} at {x['short']}: {x['days_left']} days left (worst case {x['days_pess']}), lead time {x['lead']} days, {x['risk']}" for x in ctx["at_risk"]]
# #     return "Shortage risks:\n" + "\n".join("• " + x for x in r) if r else "All stock is healthy."

# # @app.post("/api/chat")
# # def chat(b: ChatIn):
# #     ctx = context(b.city)
# #     key = os.getenv("ANTHROPIC_API_KEY")
# #     if Anthropic and key:
# #         try:
# #             r = Anthropic(api_key=key).messages.create(model=os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5"), max_tokens=500, system=SYSTEM,
# #                                                        messages=[{"role": "user", "content": f"DATA:\n{json.dumps(ctx)}\n\nQUESTION: {b.question}"}])
# #             return {"answer": r.content[0].text, "source": "claude"}
# #         except Exception:
# #             pass
# #     return {"answer": rules_answer(b.question, ctx), "source": "rules"}

# """MediNexus API (FastAPI). Run: uvicorn main:app --reload"""
# import json
# import logging
# import os

# from fastapi import FastAPI, HTTPException
# from fastapi.responses import FileResponse
# from pydantic import BaseModel, Field

# import db
# import engine

# try:
#     from anthropic import Anthropic
# except ImportError:
#     Anthropic = None

# log = logging.getLogger("medinexus")

# db.init()
# app = FastAPI(title="MediNexus API")
# # No CORS middleware: the frontend is served from this same server, so cross-origin access is not needed.

# INDEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")


# # ---------- Request models (size limits stop oversized / abusive input) ----------
# class StockIn(BaseModel):
#     city: str = Field(max_length=40)
#     medicine: str = Field(max_length=80)
#     facility: str = Field(max_length=80)
#     qty: int = Field(ge=0, le=1_000_000)
#     user: str = Field("pharmacist", max_length=40)


# class ApproveIn(BaseModel):
#     city: str = Field(max_length=40)
#     medicine_id: int = Field(ge=0)
#     to_id: int = Field(ge=0)
#     user: str = Field("pharmacist", max_length=40)


# class SimIn(BaseModel):
#     city: str = Field(max_length=40)
#     demand_change: float = Field(30, ge=-50, le=300)
#     supplier_delay: int = Field(3, ge=0, le=30)


# class ChatIn(BaseModel):
#     city: str = Field(max_length=40)
#     question: str = Field(min_length=1, max_length=500)


# class LoginIn(BaseModel):
#     name: str = Field(min_length=1, max_length=60)
#     email: str = Field(min_length=3, max_length=100)


# def rows_or_404(city):
#     R = engine.build_rows(city)
#     if not R:
#         raise HTTPException(404, "Unknown city")
#     return R


# @app.get("/")
# def home():
#     """Serve the single-page frontend."""
#     return FileResponse(INDEX)


# @app.get("/script.css")
# def css():
#     """Serve the stylesheet that index.html links to."""
#     return FileResponse(os.path.join(os.path.dirname(INDEX), "script.css"), media_type="text/css")


# @app.get("/api/health")
# def health():
#     return {"ok": True, "ai": bool(Anthropic and os.getenv("ANTHROPIC_API_KEY"))}


# @app.get("/api/inventory")
# def inventory(city: str = "Gurugram"):
#     """Stock, daily use and expiry per medicine, one value per facility."""
#     R = rows_or_404(city)
#     first = R[0]["medicine_id"]
#     meds, order = {}, []
#     for r in R:
#         if r["medicine_id"] not in meds:
#             meds[r["medicine_id"]] = dict(n=r["medicine"], s=[], u=[], e=[], x=[], l=r["lead_base"], c=r["cost"])
#             order.append(r["medicine_id"])
#         m = meds[r["medicine_id"]]
#         m["s"].append(r["stock"])
#         m["u"].append(round(r["daily"], 2))
#         m["e"].append(r["expiry_w"])
#         m["x"].append(r["units_at_risk"])
#     return dict(
#         fc=[r["facility"] for r in R if r["medicine_id"] == first],
#         fs=[r["short"] for r in R if r["medicine_id"] == first],
#         m=[meds[i] for i in order],
#     )


# @app.post("/api/stock")
# def set_stock(b: StockIn):
#     """Set the total stock of one medicine at one facility (adjusts batches, logs to audit)."""
#     with db.get() as c:
#         f = c.execute("SELECT id FROM facilities WHERE city=? AND name=?", (b.city, b.facility)).fetchone()
#         m = c.execute("SELECT id FROM medicines WHERE city=? AND name=?", (b.city, b.medicine)).fetchone()
#         if not f or not m:
#             raise HTTPException(404, "Unknown facility or medicine")
#         cur = c.execute("SELECT COALESCE(SUM(qty),0) FROM batches WHERE facility_id=? AND medicine_id=?", (f[0], m[0])).fetchone()[0]
#         diff = max(0, b.qty) - cur
#         for r in c.execute("SELECT id,qty FROM batches WHERE facility_id=? AND medicine_id=? ORDER BY expiry DESC", (f[0], m[0])).fetchall():
#             if diff == 0:
#                 break
#             step = diff if diff > 0 else -min(-diff, r["qty"])
#             c.execute("UPDATE batches SET qty=qty+? WHERE id=?", (step, r["id"]))
#             diff -= step
#             if diff > 0:
#                 break
#         if diff > 0:  # no batch yet: create one
#             c.execute("INSERT INTO batches(facility_id,medicine_id,batch_no,qty,expiry) VALUES(?,?,?,?,date('now','+180 day'))", (f[0], m[0], "MANUAL", diff))
#         db.audit(c, b.user, "STOCK_UPDATED", f"{b.medicine} at {b.facility}: {cur} -> {b.qty}")
#     return {"ok": True}


# @app.get("/api/forecast")
# def forecast(city: str = "Gurugram"):
#     return [engine.public(r) for r in rows_or_404(city)]


# @app.get("/api/expiry")
# def expiry(city: str = "Gurugram"):
#     """Batch-level expiry risk: units that the forecast says will not be used before the batch expires."""
#     return [dict(facility=r["short"], medicine=r["medicine"], batch_no=b["batch_no"], qty=b["qty"], days=b["days"], units_at_risk=b["at_risk"], value_at_risk=round(b["at_risk"] * r["cost"]))
#             for r in rows_or_404(city) for b in r["batches"]]


# @app.get("/api/transfers/proposals")
# def proposals(city: str = "Gurugram"):
#     return engine.proposals(city)


# @app.post("/api/transfers/approve")
# def approve(b: ApproveIn):
#     """Human approval step: the transfer is re-validated on the server before stock moves."""
#     try:
#         return engine.apply_transfer(b.city, b.medicine_id, b.to_id, b.user)
#     except ValueError as e:
#         raise HTTPException(409, str(e))


# @app.get("/api/transfers")
# def transfers():
#     with db.get() as c:
#         return [dict(r) for r in c.execute("""SELECT t.id,t.qty,t.status,t.approved_by,t.created_at,m.name medicine,f1.short from_f,f2.short to_f FROM transfers t
#             JOIN medicines m ON m.id=t.medicine_id JOIN facilities f1 ON f1.id=t.from_id JOIN facilities f2 ON f2.id=t.to_id ORDER BY t.id DESC LIMIT 20""")]


# @app.get("/api/insights")
# def insights(city: str = "Gurugram"):
#     return engine.insights(city)


# @app.post("/api/simulate")
# def simulate(b: SimIn):
#     return engine.simulate(b.city, 1 + b.demand_change / 100, b.supplier_delay)


# @app.get("/api/audit")
# def audit_log():
#     """Latest 50 actions. Emails are never written to the audit log."""
#     with db.get() as c:
#         return [dict(r) for r in c.execute("SELECT ts,user,action,detail FROM audit_log ORDER BY id DESC LIMIT 50")]


# @app.post("/api/login")
# def login(b: LoginIn):
#     """Demo profile only (no real authentication)."""
#     if "@" not in b.email:
#         raise HTTPException(422, "Invalid email")
#     with db.get() as c:
#         c.execute("INSERT OR IGNORE INTO users(name,email,role,created_at) VALUES(?,?,?,datetime('now'))", (b.name, b.email, "pharmacist"))
#         db.audit(c, b.name, "LOGIN", "")  # do not expose the email in the public audit log
#     return {"ok": True}


# # Patient endpoints (GET/PUT /api/patients) were removed on purpose:
# # patient records stay in the browser only, so no personal data is stored on the public server.


# @app.post("/api/reset")
# def reset(city: str = "Gurugram"):
#     with db.get() as c:
#         db.seed_city(c, city)
#         db.audit(c, "system", "RESET", city)
#     return {"ok": True}


# # ---------- AI assistant: intent-aware answers from live MediNexus data ----------
# SYSTEM = (
#     "You are NexusAI, the assistant of MediNexus, a medicine supply intelligence platform. "
#     "Answer the user's exact question using only the supplied live data. "
#     "Follow the detected intent and do not replace one topic with a generic shortage answer. "
#     "For feedback, give platform improvement suggestions and never claim feedback was saved. "
#     "For expiry, discuss batches and expiry risk. "
#     "For hospital_stock, discuss facility-wise stock. "
#     "For transfers, discuss feasible transfer proposals. "
#     "For forecast, discuss stock coverage and predicted shortage risks. "
#     "Never invent hospitals, quantities, medicines, batches or dates. "
#     "If the data does not contain the requested information, say so clearly. "
#     "Keep answers concise and under 150 words. Do not provide clinical advice."
# )


# def detect_intent(question):
#     q = " ".join(question.lower().replace("-", " ").replace("_", " ").split())

#     # More specific categories must be checked before general stock/shortage terms.
#     if any(term in q for term in (
#         "feedback", "suggestion", "improve platform", "improve the app",
#         "improve medinexus", "user experience", "feature request"
#     )):
#         return "feedback"

#     if any(term in q for term in (
#         "expiry", "expire", "expired", "expiring", "near expiry",
#         "wastage", "batch risk"
#     )):
#         return "expiry"

#     if any(term in q for term in (
#         "transfer", "redistribution", "redistribute", "move stock",
#         "send stock", "surplus stock"
#     )):
#         return "transfer"

#     if any(term in q for term in (
#         "forecast", "forecasting", "predict", "prediction",
#         "future demand", "upcoming demand", "next week", "next month"
#     )):
#         return "forecast"

#     if any(term in q for term in (
#         "hospital", "facility", "location-wise", "location wise",
#         "which location", "which centre", "which center"
#     )) and any(term in q for term in (
#         "stock", "inventory", "available", "availability",
#         "medicine", "medicines", "low", "shortage"
#     )):
#         return "hospital_stock"

#     if any(term in q for term in (
#         "hospital stock", "facility stock", "stock availability",
#         "available stock", "total stock", "low stock", "inventory"
#     )):
#         return "hospital_stock"

#     return "shortage"


# def context(city):
#     rows = engine.build_rows(city)

#     # Keep only fields already used by the existing engine/API.
#     risky_rows = sorted(
#         (row for row in rows if row.get("risk") != "Healthy"),
#         key=lambda row: row.get("days_left", 999999)
#     )[:10]

#     facilities = {}
#     for row in rows:
#         # build_rows in the existing API exposes both facility and short labels
#         # in different places; use the available label safely.
#         facility_name = row.get("facility") or row.get("short") or "Unknown facility"
#         facility = facilities.setdefault(
#             facility_name,
#             {"facility": facility_name, "total_stock": 0, "medicines": []}
#         )
#         stock = row.get("stock", 0) or 0
#         facility["total_stock"] += stock
#         facility["medicines"].append({
#             "medicine": row.get("medicine", "Unknown medicine"),
#             "stock": stock,
#             "daily_use": round(row.get("daily", 0) or 0, 2),
#             "days_left": round(row.get("days_left", 0) or 0, 1),
#             "risk": row.get("risk", "Unknown")
#         })

#     transfers_data = engine.proposals(city, rows=rows)

#     return {
#         "city": city,
#         "hospital_stock": list(facilities.values()),
#         "at_risk": [
#             {
#                 "facility": row.get("facility") or row.get("short") or "Unknown facility",
#                 "medicine": row.get("medicine", "Unknown medicine"),
#                 "stock": row.get("stock", 0),
#                 "daily": round(row.get("daily", 0) or 0, 2),
#                 "days_left": round(row.get("days_left", 0) or 0, 1),
#                 "days_pess": round(row.get("days_pess", 0) or 0, 1),
#                 "lead": row.get("lead", 0),
#                 "safety": row.get("safety", 0),
#                 "risk": row.get("risk", "Unknown")
#             }
#             for row in risky_rows
#         ],
#         "transfers": [
#             {
#                 "medicine": proposal.get("medicine"),
#                 "from": proposal.get("from"),
#                 "to": proposal.get("to"),
#                 "qty": proposal.get("qty"),
#                 "status": proposal.get("status"),
#                 "transit_hours": proposal.get("transit_hours"),
#                 "explanation": proposal.get("explanation")
#             }
#             for proposal in transfers_data
#         ],
#         "expiring_batches": [
#             {
#                 "facility": row.get("facility") or row.get("short") or "Unknown facility",
#                 "medicine": row.get("medicine", "Unknown medicine"),
#                 "batch": batch.get("batch_no"),
#                 "days": batch.get("days"),
#                 "qty": batch.get("qty", 0),
#                 "units_at_risk": batch.get("at_risk", 0)
#             }
#             for row in rows
#             for batch in row.get("batches", [])
#             if (batch.get("at_risk", 0) or 0) > 0
#         ]
#     }


# def rules_answer(question, data):
#     intent = detect_intent(question)

#     if intent == "feedback":
#         return (
#             "MediNexus Feedback & Improvement Suggestions:\n"
#             "• Add configurable low-stock alerts for each hospital.\n"
#             "• Highlight medicines approaching expiry and batches at risk.\n"
#             "• Show clear source-to-destination details before approving transfers.\n"
#             "• Compare forecast demand with current stock and supplier lead time.\n"
#             "• Add filters and downloadable reports for hospital teams.\n\n"
#             "These are platform suggestions only; this response does not submit or save feedback."
#         )

#     if intent == "expiry":
#         batches = data["expiring_batches"]
#         if not batches:
#             return (
#                 f"Expiry Management for {data['city']}: "
#                 "No batches with forecasted expiry risk were found in the available data."
#             )

#         lines = [
#             f"{item['medicine']} at {item['facility']}: "
#             f"{item['units_at_risk']} units at risk, batch {item['batch']}, "
#             f"{item['days']} days to expiry."
#             for item in batches[:10]
#         ]
#         return "Expiry Management — At-Risk Batches:\n" + "\n".join(
#             "• " + line for line in lines
#         )

#     if intent == "transfer":
#         feasible = [
#             item for item in data["transfers"]
#             if str(item.get("status", "")).lower() == "feasible"
#         ]
#         if not feasible:
#             return (
#                 f"Transfer Management for {data['city']}: "
#                 "No feasible transfer proposals are available in the current data."
#             )

#         lines = [
#             f"{item.get('qty', 'N/A')} units of {item.get('medicine', 'medicine')}: "
#             f"{item.get('from', 'source unavailable')} → "
#             f"{item.get('to', 'destination unavailable')}; "
#             f"transit {item.get('transit_hours', 'N/A')} hours."
#             for item in feasible[:10]
#         ]
#         return "Feasible Stock Transfer Proposals:\n" + "\n".join(
#             "• " + line for line in lines
#         )

#     if intent == "hospital_stock":
#         hospitals = data["hospital_stock"]
#         if not hospitals:
#             return f"Hospital Stock for {data['city']}: No facility stock data is available."

#         lines = []
#         for hospital in hospitals[:10]:
#             lines.append(
#                 f"{hospital['facility']}: {hospital['total_stock']} total units."
#             )
#             flagged = [
#                 medicine for medicine in hospital["medicines"]
#                 if medicine["risk"] != "Healthy"
#             ]
#             for medicine in flagged[:3]:
#                 lines.append(
#                     f"  - {medicine['medicine']}: {medicine['stock']} units; "
#                     f"{medicine['days_left']} days of stock; risk: {medicine['risk']}."
#                 )

#         return "Hospital-wise Stock Overview:\n" + "\n".join(
#             "• " + line for line in lines
#         )

#     if intent == "forecast":
#         rows = data["at_risk"]
#         if not rows:
#             return (
#                 f"Forecast for {data['city']}: "
#                 "No at-risk medicines were identified in the current forecast data."
#             )

#         lines = [
#             f"{item['medicine']} at {item['facility']}: "
#             f"{item['days_left']} days of stock remaining "
#             f"(pessimistic estimate {item['days_pess']} days); "
#             f"supplier lead time {item['lead']} days; risk {item['risk']}."
#             for item in rows[:10]
#         ]
#         return "Demand & Shortage Forecast:\n" + "\n".join(
#             "• " + line for line in lines
#         )

#     rows = data["at_risk"]
#     if not rows:
#         return (
#             f"Shortage Analysis for {data['city']}: "
#             "No shortage risks were identified in the current inventory data."
#         )

#     lines = [
#         f"{item['medicine']} at {item['facility']}: "
#         f"{item['days_left']} days of stock remaining; "
#         f"lead time {item['lead']} days; risk {item['risk']}."
#         for item in rows[:10]
#     ]
#     return "Medicine Shortage Risk Analysis:\n" + "\n".join(
#         "• " + line for line in lines
#     )


# @app.post("/api/chat")
# def chat(b: ChatIn):
#     rows = rows_or_404(b.city)
#     data = context(b.city)
#     intent = detect_intent(b.question)

#     key = os.getenv("ANTHROPIC_API_KEY")
#     if Anthropic and key:
#         try:
#             client = Anthropic(api_key=key)
#             response = client.messages.create(
#                 model=os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5"),
#                 max_tokens=500,
#                 system=SYSTEM,
#                 messages=[{
#                     "role": "user",
#                     "content": (
#                         f"DETECTED INTENT: {intent}\n"
#                         f"QUESTION: {b.question}\n"
#                         f"LIVE MEDINEXUS DATA:\n{json.dumps(data, default=str)}"
#                     )
#                 }]
#             )

#             answer = "".join(
#                 block.text
#                 for block in response.content
#                 if getattr(block, "type", None) == "text"
#             ).strip()

#             if answer:
#                 return {
#                     "answer": answer,
#                     "source": "claude",
#                     "intent": intent
#                 }

#         except Exception:
#             log.exception("Claude call failed; using the local rules engine")

#     return {
#         "answer": rules_answer(b.question, data),
#         "source": "rules",
#         "intent": intent
#     }

