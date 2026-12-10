# MediNexus 💊

**AI-Powered Medicine Supply Chain Intelligence Platform**
*Smarter Medicine Distribution. Less Waste. Better Healthcare.*

Built for **PromptWars × Technical Community University** · Challenge: *The Last-Mile Healthcare Crisis*

## 🔗 Links

| | |
|---|---|
| Live Website | https://medinexus-v8qz.onrender.com |
| API Docs (live) | https://medinexus-v8qz.onrender.com/docs |
| GitHub Repository | https://github.com/shagunbhardwaj12-hub/MediNexus- |

> The live site runs on Render's free tier. If it was idle, the first load can take up to a minute.

---

## 🎯 Problem Statement

Healthcare facilities often face two problems at once: **medicine shortages at one location and excess stock at another**. Poor visibility, weak demand planning and slow redistribution lead to stockouts, unnecessary procurement and expired medicines.

MediNexus predicts shortages, finds surplus stock and recommends redistribution between facilities. **A human always approves a transfer before any stock moves.**

### Challenge Example (A / B / C)

| Medicine | Facility A | Facility B | Facility C |
|---|---|---|---|
| Medicine X | **5 units** | 100 units | 20 units |
| Medicine Y | 80 units | 10 units | 15 units |
| Medicine Z | 20 units | 15 units | 120 units |

- Facility A may run out of Medicine X in about 4 days.
- Facility B has more Medicine X than it needs, and some of it may expire unused.
- **MediNexus proposes a transfer from B to A**, checks safety rules, and waits for human approval.

This example runs live from the **Challenge Demo** option on the website.

---

## 🖼️ Screenshots

### 1. Home
<img width="1344" height="590" alt="MediNexus home page" src="https://github.com/user-attachments/assets/0b787592-11fe-4882-bc24-c307437a0257" />

### 2. The Problem and Challenge
<img width="1108" height="581" alt="Real-world problem and challenge" src="https://github.com/user-attachments/assets/ce3db4bd-d468-4dc8-a066-2fd3a733e856" />

### 3. Realistic Example: Facility B → Facility A
<img width="1350" height="590" alt="A/B/C challenge example" src="https://github.com/user-attachments/assets/9551da17-e173-4076-8f2c-a7450aa0743c" />

### 4. Dashboard: KPIs, stockout forecast, AI recommendations
<img width="1344" height="581" alt="Dashboard" src="https://github.com/user-attachments/assets/3a8c42c1-07ca-4223-b973-cf4d3dc3c841" />

### 5. Stockout Prediction
<img width="1344" height="581" alt="Stockout Prediction" src="https://github.com/user-attachments/assets/2787d29f-41b0-423c-b3f1-40b10c2b6ff9" />

### 6. Expiry Management
<img width="1348" height="581" alt="Expiry Management" src="https://github.com/user-attachments/assets/f7314f99-c662-4af5-be4d-965d6f8794c3" />

### 7. What-if Simulation (+30% demand, 3-day supplier delay)
<img width="1345" height="581" alt="What-if Simulation" src="https://github.com/user-attachments/assets/c29b440d-2192-41fb-b2f1-0d0f83f649c4" />

### 8. AI Decision Intelligence
<img width="1343" height="581" alt="AI Decision Intelligence" src="https://github.com/user-attachments/assets/573fa5f1-7d3d-4b30-a1c1-0c2ef184946f" />

### 9. Smart Redistribution (human approval with safety checks)
<img width="1340" height="581" alt="Smart Redistribution" src="https://github.com/user-attachments/assets/b064c192-4911-4422-a7af-6e9861a31fae" />

---

## 🚀 What MediNexus Answers

- Which medicines are running low?
- Which medicines are at risk of expiring?
- Where is excess inventory available?
- Where should medicines be redistributed?
- What medicines may be needed in the future?
- What actions reduce supply-chain risk and wastage?

---

## 🤖 Where AI Is Used

| Feature | How it works |
|---|---|
| **NexusAI assistant** | Google Gemini answers questions using live MediNexus data (stock, expiry, transfers, forecasts) |
| **Fallback** | If Gemini is unavailable, a built-in rules engine answers instead, so the app never breaks |
| **Forecasting** | Rules-based demand forecast (damped trend on 30 days of consumption) in `engine.py` |
| **Risk, expiry and transfers** | Rules-based logic in `engine.py`, with plain-language explanations in AI Decision Intelligence |
| **Human approval** | AI only recommends. Authorised staff approve every transfer, and the server re-validates it |

Nothing is hardcoded. All numbers come from the database and are calculated live.

---

## ✨ Key Features

1. **Smart Inventory Management**: facility-wise stock, editable stock with live updates, days-of-cover, low-stock and surplus detection.
2. **Stockout Prediction**: days of stock left from daily consumption, compared with supplier lead time. Risk levels: Healthy, High, Critical.
3. **Expiry Management**: batch-level expiry tracking, units unlikely to be used before expiry, value at risk, suggested actions.
4. **Smart Redistribution**: matches surplus at one facility with shortage at another and creates transfer proposals with safety checks and a human approval step.
5. **Procurement Intelligence**: order quantity from lead time plus 30 days of use, estimated cost, purchase order status.
6. **AI Decision Intelligence and What-if Simulation**: explains why a medicine is at risk and simulates demand increase and supplier delay.
7. **Patient Management**: register patients, tests and payments. Medicine given reduces facility stock. Patient records stay in the browser only.
8. **NexusAI Assistant**: ask about stock, expiry, transfers, forecasts and facility comparison.
9. **Analytics and Audit Trail**: inventory value, healthy-stock ratio, CSV report download, audit log of stock updates, transfers and logins.

---

## 🖥️ Platform Modules

| Module | Purpose |
|---|---|
| Dashboard | Overall supply-chain overview |
| Alerts | Shortage and expiry alerts |
| Medicine Inventory | Stock monitoring and editing |
| Stockout Prediction | Future demand and stock-out dates |
| Expiry Management | Batch expiry risk |
| Smart Redistribution | Transfer recommendations and approval |
| AI Decision Intelligence | Risk reasons and actions |
| What-if Simulation | Demand and delay scenarios |
| Procurement | Replenishment planning |
| Audit and Transfers | Activity tracking |
| Analytics and Reports | Performance and CSV export |
| Patients | Patient and payment records |
| NexusAI | AI assistant chat |

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript, responsive dashboard, SVG charts (light theme by default) |
| Backend | Python, FastAPI, Pydantic, REST API |
| Database | SQLite (facilities, medicines, batches, transfers, users, audit log) |
| AI | Google Gemini (`google-genai`) with a rules-engine fallback |
| Deployment | Render |

---

## 📁 Project Structure

```
MediNexus-/
├── medinexus-app/
│   ├── index.html          # Frontend (dashboard and all modules)
│   ├── script.css          # Stylesheet
│   └── backend/
│       ├── main.py         # FastAPI app, API routes, NexusAI
│       ├── db.py           # Schema, seed data, audit logging
│       ├── engine.py       # Forecast, expiry, transfer, procurement logic
│       ├── requirements.txt
│       ├── .env.example    # Example environment variables
│       └── test_api.py     # API tests
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Setup

**Prerequisites:** Python 3.10 or later, pip, and a modern web browser.

**1. Clone the repository**
```bash
git clone https://github.com/shagunbhardwaj12-hub/MediNexus-.git
cd MediNexus-/medinexus-app/backend
```

**2. Create a virtual environment**

Windows:
```bash
python -m venv venv
venv\Scripts\activate
```
Linux / macOS:
```bash
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Set environment variables (optional, for Gemini answers)**

Get a free key from [Google AI Studio](https://aistudio.google.com/). Copy `.env.example` to `.env`, or set the variable directly:

Windows (PowerShell):
```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```
Linux / macOS:
```bash
export GEMINI_API_KEY="your_api_key_here"
```

| Variable | Required | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | Optional | Enables Gemini answers in NexusAI |
| `GEMINI_MODEL` | Optional | Gemini model name (default is set in `main.py`) |

Without a key, NexusAI still works using the built-in rules engine.

**5. Start the server**
```bash
uvicorn main:app --reload
```

**6. Open MediNexus**

Open the URL shown in the terminal (usually http://127.0.0.1:8000).

---

## 🧪 Running Tests

From the `backend` folder:
```bash
pip install pytest
pytest test_api.py
```

---

## ☁️ Deploying on Render

1. Create a new **Web Service** from this GitHub repo.
2. Set **Root Directory** to `medinexus-app/backend`.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Under **Environment**, add `GEMINI_API_KEY` (and optionally `GEMINI_MODEL`).
6. Deploy, then open `/api/health` and check that `"ai": true`.

---

## 🔗 Backend API

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/health` | GET | Health check and AI status |
| `/api/inventory` | GET | Stock, daily use and expiry per medicine |
| `/api/stock` | POST | Set stock for a medicine at a facility |
| `/api/forecast` | GET | Demand forecast and stock-out risk |
| `/api/expiry` | GET | Batch-level expiry risk |
| `/api/transfers/proposals` | GET | Suggested transfers |
| `/api/transfers/approve` | POST | Approve a transfer (human approval) |
| `/api/transfers` | GET | Latest transfers |
| `/api/insights` | GET | Intelligence insights |
| `/api/simulate` | POST | What-if simulation |
| `/api/audit` | GET | Latest audit log entries |
| `/api/login` | POST | Demo login profile |
| `/api/chat` | POST | NexusAI assistant |
| `/api/reset` | POST | Reset demo data for a city |

Full request and response schemas are available at `/docs` while the server is running.

---

## 🧠 How MediNexus Works

```
Healthcare Facilities
        ↓
  Inventory Data
        ↓
  Demand Analysis
        ↓
 Forecasting Engine
        ↓
 Risk and Expiry Analysis
        ↓
 Redistribution Engine (human approval)
        ↓
 Procurement Recommendations
        ↓
 NexusAI explains and answers questions
        ↓
 Better Medicine Availability
```

---

## 🌍 Expected Impact

- Fewer medicine stockouts
- Less expiry-related wastage
- Better use of existing inventory
- Fewer unnecessary purchases
- Better coordination between facilities
- Faster, data-driven decisions

*Impact figures come from demo data and should be validated with real operational data before being treated as measured results.*

---

## 🔐 Security and Data Considerations

- The API key is read from an environment variable on the server. It is never in frontend code or the repository.
- `.env` files are excluded through `.gitignore`.
- Request inputs have size and range limits on the server.
- Transfers are re-validated on the server before stock moves.
- Emails are never written to the audit log.
- Patient records stay in the browser and are not stored on the server.
- Real deployments need proper authentication and role-based access.

---

## ⚠️ Project Status

MediNexus is a demonstration and development project. It uses demo and simulated data and is **not a certified medical system**. It must not be the sole basis for real-world clinical or medicine distribution decisions without validation, security controls and testing.

---

## 🔮 Future Enhancements

- Machine-learning demand forecasting
- Map view with geographic redistribution optimization
- Multi-hospital network integration
- Real-time inventory sync
- QR and barcode medicine tracking
- Role-based authentication
- Integration with hospital management systems
- Scalable cloud database

---

## 👩‍💻 Author

**Shagun Bhardwaj**
Dronacharya College of Engineering, Gurugram, India
GitHub: [shagunbhardwaj12-hub](https://github.com/shagunbhardwaj12-hub)

*MediNexus: Smarter Medicine Distribution. Less Waste. Better Healthcare.*
