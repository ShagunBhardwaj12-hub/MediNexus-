# MediNexus 💊

**AI-Powered Medicine Supply Chain Intelligence Platform**
*Smarter Medicine Distribution. Less Waste. Better Healthcare.*

## 🔗 Links

- **Live Website (Render):** https://medinexus-v8qz.onrender.com/
- **GitHub Pages:** https://shagunbhardwaj12-hub.github.io/MediNexus-/
- **GitHub Repository:** https://github.com/shagunbhardwaj12-hub/MediNexus-

---

MediNexus is an intelligent healthcare supply chain management platform designed to improve medicine availability, prevent stockouts, minimize expiry-related wastage, and optimize medicine distribution across healthcare facilities.

It combines inventory management, demand forecasting, expiry risk analysis, intelligent redistribution, procurement recommendations, analytics, and AI-assisted decision support into one unified platform.

## 🚀 Project Overview

Healthcare facilities often face two problems simultaneously: medicine shortages at one location and excess inventory at another. Poor inventory visibility, inaccurate demand planning, and delayed redistribution can also lead to unnecessary procurement and medicine expiry.

MediNexus addresses these challenges through centralized inventory visibility and data-driven decision-making.

The platform helps healthcare facilities understand:

- Which medicines are running low?
- Which medicines are at risk of expiring?
- Where is excess inventory available?
- Where should medicines be redistributed?
- What medicines may be required in the future?
- What actions can reduce supply-chain risks and wastage?

## ✨ Key Features

### 1. Smart Inventory Management
- Centralized medicine inventory monitoring
- Facility-wise stock visibility
- Available stock and consumption tracking
- Days-of-cover calculations
- Identification of low-stock and surplus medicines

### 2. AI-Powered Demand Forecasting
- Analyze historical medicine consumption
- Estimate future medicine requirements
- Identify potential stockout situations
- Support data-driven inventory planning

### 3. Expiry Management
- Monitor medicine batch expiry information
- Identify medicines approaching expiry
- Highlight expiry-related risks
- Support better stock rotation and redistribution decisions

### 4. Intelligent Medicine Redistribution
- Identify surplus stock across facilities
- Detect medicine shortages at other locations
- Generate redistribution recommendations
- Support transfer proposals and approval workflows
- Help reduce unnecessary procurement and medicine wastage

### 5. Procurement Intelligence
- Identify medicines requiring replenishment
- Generate procurement recommendations
- Consider stock availability, demand, and lead times
- Support smarter purchasing decisions

### 6. Decision Intelligence
- Identify inventory and supply-chain risks
- Generate actionable operational insights
- Provide a consolidated view of critical priorities

### 7. Patient Management
- Maintain patient-related records
- Support medicine dispensing workflows
- Connect patient operations with medicine availability

### 8. NexusAI Assistant
- AI-assisted supply-chain interaction
- Ask questions about inventory and medicine availability
- Get contextual insights and recommendations

### 9. Analytics & Audit Trail
- Monitor inventory and operational performance
- Track transfer activities
- Maintain an audit history
- Review important supply-chain events

## 🖥️ Platform Modules

| Module | Purpose |
|---|---|
| Dashboard | Overall supply-chain overview |
| Inventory | Medicine stock monitoring |
| Forecasting | Future demand estimation |
| Expiry Management | Batch expiry risk monitoring |
| Redistribution | Smart medicine transfer recommendations |
| Procurement | Replenishment planning |
| Decision Intelligence | Risk analysis and recommendations |
| Patient Management | Patient and dispensing workflows |
| NexusAI | AI-assisted insights |
| Analytics | Performance and operational analysis |
| Audit | Activity and transaction tracking |

## 📸 Screenshots

> Add 2–3 screenshots of your dashboard here (upload them in a `screenshots/` folder).



```
![Dashboard](screenshots/dashboard.png)
![Redistribution](screenshots/redistribution.png)
![NexusAI](screenshots/nexusai.png)
```

## 🛠️ Technology Stack

**Frontend:** HTML5, CSS3, JavaScript, responsive dashboard, interactive charts

**Backend:** Python, FastAPI, REST API architecture

**Database:** SQLite (inventory, batch, facility, patient, transfer, and audit records)

**Intelligence Layer:** Demand forecasting, inventory analytics, expiry risk analysis, redistribution algorithms, procurement logic, AI-assisted recommendations

## 📁 Project Structure

```
MediNexus-/
│
├── index.html
├── main.py
├── db.py
├── engine.py
├── requirements.txt
├── medinexus.db
├── .gitignore
└── README.md
```

- `index.html` – Frontend interface, dashboard, styling, and interactive modules
- `main.py` – FastAPI application and backend API endpoints
- `db.py` – Database schema, initialization, and demo data
- `engine.py` – Forecasting, expiry analysis, redistribution, procurement, and risk calculations
- `requirements.txt` – Python dependencies
- `medinexus.db` – SQLite database, created or initialized by the application

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.10 or later
- pip
- A modern web browser

### Step 1: Clone the Repository
```bash
git clone https://github.com/shagunbhardwaj12-hub/MediNexus-.git
cd MediNexus-
```

### Step 2: Create a Virtual Environment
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

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Set Environment Variables
Create a `.env` file in the project root (never upload this file to GitHub):

```
GEMINI_API_KEY=your_api_key_here
```

> Replace `GEMINI_API_KEY` with the exact variable name used in your code.
> On Render, add the same variable under **Environment** in the service dashboard, then redeploy.

### Step 5: Start the Backend Server
```bash
uvicorn main:app --reload
```

### Step 6: Open MediNexus
- App: http://127.0.0.1:8000/
- API docs: http://127.0.0.1:8000/docs

## 🔗 Backend API

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/health` | GET | Backend health check |
| `/api/inventory` | GET | Retrieve inventory |
| `/api/stock` | PUT | Update stock |
| `/api/forecast` | GET / POST | Demand forecasting |
| `/api/transfers/proposals` | GET | Retrieve transfer proposals |
| `/api/transfers` | GET / POST | Transfer operations |
| `/api/transfers/approve` | POST | Approve transfers |
| `/api/insights` | GET | Retrieve intelligence insights |
| `/api/simulate` | POST | Run supply-chain simulations |
| `/api/audit` | GET | Retrieve audit history |
| `/api/chat` | POST | NexusAI assistant |
| `/api/patients` | GET / POST | Patient operations |
| `/api/reset` | POST | Reset demo data |

Full API schema is available at `/docs` while the backend is running.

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
 Risk & Expiry Analysis
        ↓
 Redistribution Engine
        ↓
 Procurement Recommendations
        ↓
 Better Medicine Availability
```

## 🌍 Expected Impact

- Reduce medicine stockout situations
- Minimize expiry-related medicine wastage
- Improve inventory utilization
- Reduce unnecessary procurement
- Improve coordination between healthcare facilities
- Enable faster, data-driven supply-chain decisions

*Impact percentages should be validated through actual operational data before being treated as measured results.*

## 🔐 Security & Data Considerations

- API keys are kept on the backend in environment variables, never in frontend code
- `.env` is listed in `.gitignore` and is not uploaded to GitHub
- Authentication and role-based access are needed before production use
- Patient information and inventory records must be protected
- All stock and transfer operations are validated on the server

## ⚠️ Project Status

MediNexus is a demonstration and development project. It uses demo/simulated data and is not a certified medical system. It should not be the sole basis for real-world clinical or medicine distribution decisions without proper validation, security controls, and testing.

## 🔮 Future Enhancements

- Advanced machine-learning demand forecasting
- Multi-hospital network integration
- Real-time inventory synchronization
- QR code and barcode-based medicine tracking
- Role-based authentication
- Geographical redistribution optimization
- Integration with hospital management systems
- Scalable cloud database infrastructure

## 👩‍💻 Author

**Shagun Bhardwaj**
GitHub: [shagunbhardwaj12-hub](https://github.com/shagunbhardwaj12-hub)

---

*MediNexus – Smarter Medicine Distribution. Less Waste. Better Healthcare.*
