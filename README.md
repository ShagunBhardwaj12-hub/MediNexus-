# MediNexus: Medicine Supply Intelligence

Predicts medicine shortages, finds surplus stock and recommends safe stock transfers between healthcare facilities.
Challenge: *The Last-Mile Healthcare Crisis: Preventing Essential Medicine Stockouts Before They Happen*.

## Run (VS Code terminal)
```
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```
Open http://127.0.0.1:8000 . The top bar shows "FastAPI + SQLite connected".

Optional, for Claude answers in NexusAI (the key stays on the server):
- PowerShell: `$env:ANTHROPIC_API_KEY="your-key"`
- cmd: `set ANTHROPIC_API_KEY=your-key`
Without a key, NexusAI answers from live data with a rules engine and says so.

## What is inside
| File | Purpose |
|---|---|
| `index.html` | Frontend (works offline in demo mode if the backend is not running) |
| `backend/db.py` | SQLite schema (facilities, medicines, batches, consumption, transfers, audit_log, users, patients) and simulated seed data |
| `backend/engine.py` | Forecasting, safety stock, risk, constrained redistribution, what-if simulation, explanations |
| `backend/main.py` | FastAPI endpoints and the AI assistant |

## How it works
1. **Demand forecast:** damped-trend exponential smoothing on 30 days of consumption; 7/15/30-day totals with an 80% range.
2. **Safety stock and risk:** 95% service level over supplier lead time; risk uses expected and worst-case days of cover.
3. **Expiry-aware redistribution:** picks donor batches earliest-expiry first, checks remaining shelf life at arrival, donor minimum stock, transit time versus stock-out, and cold chain.
4. **What-if simulation:** demand spike and supplier delay run through the same engine.
5. **Explainable AI:** every recommendation lists the figures and checks behind it.
6. **Human approval:** transfers are re-validated on the server, then written to the database and the audit log.

Data is simulated. Not for clinical use.
