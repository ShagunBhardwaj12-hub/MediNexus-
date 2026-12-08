# MediNexus 💊

LIVE WEBSITE:- 
Of render deployed link
 https://medinexus-v8qz.onrender.com/

Available at your primary URL of GitHub  https://shagunbhardwaj12-hub.github.io/MediNexus-/
### AI-Powered Medicine Supply Chain Intelligence Platform

<p align="center">
  <strong>Smarter Medicine Distribution. Less Waste. Better Healthcare.</strong>
</p>

MediNexus is an intelligent healthcare supply chain management platform designed to improve medicine availability, prevent stockouts, minimize expiry-related wastage, and optimize medicine distribution across healthcare facilities.

It combines inventory management, demand forecasting, expiry risk analysis, intelligent redistribution, procurement recommendations, analytics, and AI-assisted decision support into one unified platform.

---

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

---

## ✨ Key Features

### 1. Smart Inventory Management
- Centralized medicine inventory monitoring.
- Facility-wise stock visibility.
- Available stock and consumption tracking.
- Days-of-cover calculations.
- Identification of low-stock and surplus medicines.

### 2. AI-Powered Demand Forecasting
- Analyze historical medicine consumption.
- Estimate future medicine requirements.
- Identify potential stockout situations.
- Support data-driven inventory planning.

### 3. Expiry Management
- Monitor medicine batch expiry information.
- Identify medicines approaching expiry.
- Highlight expiry-related risks.
- Support better stock rotation and redistribution decisions.

### 4. Intelligent Medicine Redistribution
- Identify surplus stock across facilities.
- Detect medicine shortages at other locations.
- Generate redistribution recommendations.
- Support transfer proposals and approval workflows.
- Help reduce unnecessary procurement and medicine wastage.

### 5. Procurement Intelligence
- Identify medicines requiring replenishment.
- Generate procurement recommendations.
- Consider stock availability, demand, and lead times.
- Support smarter purchasing decisions.

### 6. Decision Intelligence
- Identify inventory and supply-chain risks.
- Generate actionable operational insights.
- Support informed inventory decisions.
- Provide a consolidated view of critical priorities.

### 7. Patient Management
- Maintain patient-related records.
- Support medicine dispensing workflows.
- Connect patient operations with medicine availability.

### 8. NexusAI Assistant
- AI-assisted supply-chain interaction.
- Ask questions about inventory and medicine availability.
- Get contextual insights and recommendations.

### 9. Analytics & Audit Trail
- Monitor inventory and operational performance.
- Track transfer activities.
- Maintain an audit history.
- Review important supply-chain events.

---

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

---

## 🛠️ Technology Stack

### Frontend
- HTML5
- CSS3
- JavaScript
- Responsive dashboard interface
- Interactive charts and data visualizations

### Backend
- Python
- FastAPI
- REST API architecture

### Database
- SQLite
- Relational data management
- Inventory, batch, facility, patient, transfer, and audit records

### Intelligence Layer
- Demand forecasting
- Inventory analytics
- Expiry risk analysis
- Redistribution algorithms
- Procurement logic
- AI-assisted recommendations

---

## 📁 Project Structure

The main application files are organized around the frontend and backend:

```text
MediNexus/
│
├── index.html
│
├── main.py
├── db.py
├── engine.py
│
├── requirements.txt
│
├── medinexus.db
│
└── README.md
```

**File responsibilities:**

- `index.html` – Frontend interface, dashboard, styling, and interactive modules.
- `main.py` – FastAPI application and backend API endpoints.
- `db.py` – Database schema, initialization, and demo data.
- `engine.py` – Forecasting, expiry analysis, redistribution, procurement, and risk calculations.
- `requirements.txt` – Python dependencies.
- `medinexus.db` – SQLite database created or initialized by the application.

*The database file may be generated automatically when the backend initializes.*

---

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.10 or later
- pip
- A modern web browser
- Windows, Linux, or macOS

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/MediNexus.git
```

Navigate to the project directory:

```bash
cd MediNexus
```

### Step 2: Create a Virtual Environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Start the Backend Server

From the directory containing `main.py`, run:

```bash
uvicorn main:app --reload
```

### Step 5: Open MediNexus

Open the application in your browser:

```text
http://127.0.0.1:8000/
```

Backend API documentation:

```text
http://127.0.0.1:8000/docs
```

*The frontend URL assumes the FastAPI application is configured to serve the frontend at its root route.*

---

## 🔗 Backend API

The backend provides REST endpoints for communication between the frontend and database.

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

For the complete available API schema and request details, visit `/docs` while the backend is running.

---

## 🧠 How MediNexus Works

```text
Healthcare Facilities
         |
         v
   Inventory Data
         |
         v
   Demand Analysis
         |
         v
  Forecasting Engine
         |
         v
  Risk & Expiry Analysis
         |
         v
 Redistribution Engine
         |
         v
 Procurement Recommendations
         |
         v
 Intelligent Decisions
         |
         v
 Better Medicine Availability
```

MediNexus processes inventory and consumption information to identify supply-chain risks and generate recommendations that help facilities make better operational decisions.

---

## 🌍 Expected Impact

MediNexus aims to:

- Reduce medicine stockout situations.
- Minimize expiry-related medicine wastage.
- Improve inventory utilization.
- Reduce unnecessary procurement.
- Improve coordination between healthcare facilities.
- Enable faster, data-driven supply-chain decisions.
- Improve visibility into medicine availability.

Impact percentages should be validated through actual operational data before being treated as measured results.

---

## 🔐 Security & Data Considerations

- Keep API keys and sensitive credentials on the backend.
- Do not expose private keys in frontend JavaScript.
- Use authentication and role-based access controls before production deployment.
- Protect patient information and sensitive inventory records.
- Use secure database backups and access controls.
- Validate all medicine stock and transfer operations on the server.

---

## ⚠️ Project Status

MediNexus is a demonstration and development project showcasing intelligent medicine inventory and healthcare supply-chain management.

It uses database records and demo/simulated data to demonstrate its workflows. It is not a certified medical system and should not be used as the sole basis for clinical or real-world medicine distribution decisions without appropriate validation, security controls, and operational testing.

---

## 🔮 Future Enhancements

- Advanced machine-learning demand forecasting.
- Multi-hospital network integration.
- Real-time inventory synchronization.
- QR code and barcode-based medicine tracking.
- Enhanced role-based authentication.
- Advanced geographical redistribution optimization.
- Integration with hospital management systems.
- Cloud deployment and scalable database infrastructure.
- More comprehensive AI-powered supply-chain analytics.

---

## 👨‍💻 Project

**MediNexus – AI-Powered Medicine Supply Chain Intelligence Platform**

Built to demonstrate how intelligent analytics, forecasting, and coordinated inventory management can help create a more efficient healthcare supply ecosystem.
Github :- https://shagunbhardwaj12-hub.github.io/MediNexus-/
**Smarter Medicine Distribution. Less Waste. Better Healthcare.**
