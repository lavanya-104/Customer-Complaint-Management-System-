# ResolveAI — AI-Powered Customer Complaint Management System (CCMS)

> *Complaint Intelligence Platform — "Turning complaints into solutions."*
> 
> Part of the **GoodSpace Ecosystem**.

ResolveAI is a modern, enterprise-grade administrative complaint management and AI intelligence dashboard. It transforms unstructured customer complaints into actionable resolutions, automated category triages, root-cause detections, and Voice of Customer (VoC) analytics.

---

## Brand Identity & Design System

- **Primary Background**: `#F8F6F8`
- **Light Lavender**: `#D9D0DE`
- **Muted Mauve**: `#BC8DA0`
- **Primary Berry**: `#A04668`
- **Accent Berry**: `#AB4967`
- **Dark Forest Green**: `#0C1713`
- **White**: `#FFFFFF`

---

## Key Features

1. **Executive Operations Overview**:
   - Real-time KPI summary (Total Received, Pending, Resolved, High-Priority, Resolution Rate, Mean Resolution Hours).
   - Influx vs Resolution Velocity Recharts Area Chart.
   - Donut charts for customer sentiment polarity (Positive, Neutral, Negative).
   - Category distribution and lifecycle status breakdowns.
   - High-priority SLA violation monitor and live audit feed.

2. **Complaints Management**:
   - Live search across Complaint ID, customer name, email, and complaint text.
   - Multi-criteria filtering by Category, Status, Priority, and Sentiment.
   - Interactive Complaint Detail Drawer with status transitions, priority reassignment, internal notes audit log, and resolution commit.
   - Export filtered cases to CSV.

3. **AI Complaint Intelligence**:
   - Decoupled NLP pre-triage engine for automated categorization and sentiment scoring.
   - Confidence score indicators.
   - Entity & keyword extraction with root-cause clustering.
   - Automated resolution playbook recommendations.
   - Explicit labeling distinguishing live models from simulation modes.

4. **Customer 360 Profiles**:
   - Lifetime order counts and total spent.
   - Customer tier classifications (VIP, Loyalty Gold, Standard).
   - Full dispute history and resolution speed tracking.

5. **Voice of Customer (VoC)**:
   - Aggregated sentiment index.
   - Weighted keyword frequency cloud.
   - Trending complaint topics with impacted product SKU attribution.
   - Systemic customer dissatisfaction friction points & suggested product interventions.

---

## Project Structure

```text
ResolveAI/
├── frontend/                   # React + Vite + Tailwind CSS Admin Dashboard
│   ├── src/
│   │   ├── components/
│   │   │   ├── layout/         # Sidebar, Topbar, NotificationDropdown, Layout
│   │   │   ├── dashboard/      # KpiCard, TrendChart, Donut, CategoryBar, etc.
│   │   │   ├── complaints/     # Filters, Table, Drawer, AiTriageCard, Modal
│   │   │   ├── customers/      # CustomerTable, CustomerDrawer
│   │   │   └── common/         # Button, Badge, Spinner, DemoBanner, EmptyState
│   │   ├── pages/              # Overview, Complaints, Customers, Analytics, VoC, Settings, Help
│   │   ├── services/           # api.js, complaintsService, customersService, etc.
│   │   ├── context/            # AppContext, AuthContext
│   │   ├── data/               # Rich realistic mock datasets
│   │   └── utils/              # formatters, constants, exportCsv
│   ├── package.json
│   └── vite.config.js
│
└── backend/                    # FastAPI + SQLAlchemy + Pydantic REST API
    ├── app/
    │   ├── api/                # auth, complaints, customers, analytics, ai routers
    │   ├── core/               # config, security (JWT & password hashing)
    │   ├── models/             # Complaint, Customer, User, InternalNote models
    │   ├── schemas/            # Pydantic validation schemas
    │   ├── services/           # Business logic & AI NLP service layer
    │   ├── db/                 # session, base, seed_data
    │   └── main.py             # FastAPI entrypoint
    ├── requirements.txt
    ├── .env.example
    └── README.md
```

---

## How to Run Independently

### Frontend
```bash
cd ResolveAI/frontend
npm install
npm run dev
```
Access at: [http://localhost:5173](http://localhost:5173)

### Backend
```bash
cd ResolveAI/backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python -m app.main
```
Access Swagger UI at: [http://localhost:8000/docs](http://localhost:8000/docs)
