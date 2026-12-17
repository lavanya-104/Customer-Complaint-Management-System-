# ResolveAI — AI-Powered Customer Complaint Management System (CCMS)
### Complaint Intelligence Platform | GoodSpace Ecosystem
*"Turning complaints into solutions."*

---

## 1. Executive Summary & Verification Status

ResolveAI has been completely developed, tested, and validated as a production-grade full-stack customer complaint management system.

| Layer | Technology | Status | Access URL |
|---|---|---|---|
| **Frontend** | React 18, Vite, Tailwind CSS, Lucide, Recharts | **Active & Verified** | `http://localhost:5173/` |
| **Backend** | Python FastAPI, Uvicorn | **Active & Verified** | `http://localhost:8000/` |
| **API Documentation** | Swagger UI / OpenAPI 3.0 | **Active & Verified** | `http://localhost:8000/docs` |
| **Database** | SQLAlchemy 2.0 ORM (PostgreSQL & SQLite) | **Initialized & Seeded** | Automatic init with realistic data |
| **NLP Engine** | Decoupled Triage Service Adapter | **Active** | `/api/ai/analyze` |

---

## 2. Brand Identity & Design System Compliance

All specifications for brand aesthetic, typography, and color tokens were applied:

- **Primary Background**: `#F8F6F8` (Crisp, clean SaaS canvas)
- **Light Lavender**: `#D9D0DE` (Subtle borders & surface accents)
- **Muted Mauve**: `#BC8DA0` (Supporting brand badges & secondary icons)
- **Primary Berry**: `#A04668` (Primary CTAs, navigation highlights & badges)
- **Accent Berry**: `#AB4967` (Secondary highlights & interactive hover states)
- **Dark Forest Green**: `#0C1713` (Sidebar navigation and typography anchors)
- **White**: `#FFFFFF` (Elevated card containers)

---

## 3. Architecture & Directory Layout

```text
Goodspace_Ecosystem/
│
├── GoodSpace/                          # Customer-facing e-commerce website (Reserved)
│   ├── frontend/
│   └── backend/
│
├── ResolveAI/                          # Admin dashboard application
│   ├── frontend/                       # React.js + Vite + Tailwind CSS
│   │   ├── src/
│   │   │   ├── components/
│   │   │   │   ├── layout/             # Sidebar, Topbar, NotificationDropdown, Layout
│   │   │   │   ├── dashboard/          # KpiCard, TrendChart, Donut, CategoryBar, etc.
│   │   │   │   ├── complaints/         # ComplaintDrawer, ComplaintFilters, ComplaintTable, etc.
│   │   │   │   ├── customers/          # CustomerTable, CustomerDrawer
│   │   │   │   └── common/             # Button, Badge, LoadingSpinner, EmptyState, DemoModeBanner
│   │   │   ├── pages/                  # Overview, Complaints, Customers, Analytics, VoC, Settings, Help
│   │   │   ├── services/               # api.js, complaintsService, customersService, aiService
│   │   │   ├── context/                # AppContext (Demo/Live toggle), AuthContext
│   │   │   ├── data/                   # Realistic seed datasets
│   │   │   └── utils/                  # formatters, constants, exportCsv
│   │   ├── package.json
│   │   ├── tailwind.config.js
│   │   └── vite.config.js
│   │
│   └── backend/                        # FastAPI + SQLAlchemy + Pydantic
│       ├── app/
│       │   ├── api/                    # auth, complaints, customers, analytics, ai routers
│       │   ├── core/                   # config, security (JWT & password hashing)
│       │   ├── models/                 # Complaint, Customer, User, InternalNote models
│       │   ├── schemas/                # Pydantic validation models
│       │   ├── services/               # Complaint, Customer, Analytics, AI NLP services
│       │   ├── db/                     # session, base, seed_data
│       │   └── main.py                 # FastAPI application entrypoint
│       ├── requirements.txt
│       ├── .env.example
│       └── README.md
│
├── shared/                             # Shared data models & tokens
├── docs/                               # Architecture diagrams & specs
├── README.md                           # Monorepo ecosystem overview
└── .gitignore                          # Global workspace ignore rules
```

---

## 4. Implemented Modules & Capabilities

### 1. Overview Dashboard (`/`)
- **KPI Metrics**: Total complaints, Pending, Resolved, High-priority, Resolution rate (80.3%), and Average resolution time (4.8 hrs).
- **Interactive Recharts**:
  - Complaints Influx vs Resolution Velocity (Area Chart).
  - Customer Sentiment Distribution (Donut Chart).
  - Complaint Category Distribution (Horizontal Bar Chart).
  - Lifecycle Status Breakdown (Pie Chart).
- **Urgent SLA Monitor**: Real-time listing of urgent cases with SLA countdowns.
- **AI Complaint Intelligence Card**: Operational root-cause synthesis with explicit model labeling.
- **Recent Complaints Table**: Instant access to latest submissions with deep-link drawer inspection.

### 2. Complaints Management (`/complaints`)
- **Live Search & Multi-Filters**: Real-time filtering across Category (`Delivery`, `Refund`, `Payment`, `Product Quality`, etc.), Status (`Open`, `In Progress`, `Escalated`, `Resolved`, `Closed`), Priority (`Urgent`, `High`, `Medium`, `Low`), and Sentiment.
- **Complaint Detail Drawer**:
  - Live status transitions with immediate database persistence.
  - Priority and category reassignment.
  - Internal investigation notes thread.
  - Resolution commitment statement.
  - AI Intelligence panel with confidence scores, entity tags, and playbook suggestions.
- **Export to CSV**: Client-side export of filtered datasets.

### 3. Customer Directory (`/customers`)
- Customer 360-degree profile directory with total spend, order count, tier, and dispute history.
- Dedicated Customer Drawer displaying complete dispute timelines and direct complaint links.

### 4. Resolution Performance Analytics (`/analytics`)
- SLA comparison chart (Actual resolution hours vs SLA target hours).
- Systemic repeated complaint patterns with GMV revenue impact calculations.
- Configurable time ranges (`7d`, `30d`, `90d`, `1y`).

### 5. Voice of Customer — VoC (`/voc`)
- Transforms unstructured complaint narratives into actionable product insights.
- Net Sentiment Index with 7-day trend indicators.
- Interactive weighted keyword cloud.
- Trending issue clusters mapped to impacted product SKUs.
- Friction points and recommended product/operations interventions.

### 6. Platform Configuration (`/settings`)
- AI Auto-Triage confidence threshold sliders.
- Real-time toggle between **Live Backend API** and **Standalone Demo Mode**.
- Brand palette verification matrix.

### 7. Documentation & Quickstart (`/help`)
- Terminal commands, API contracts, and NLP model plug-in guidelines.

---

## 5. How to Run Independently

### Running the Frontend
```bash
cd ResolveAI/frontend
npm install
npm run dev
```
Open [http://localhost:5173](http://localhost:5173).

### Running the Backend
```bash
cd ResolveAI/backend
python -m venv venv
venv\Scripts\activate            # Windows (or `source venv/bin/activate` on Unix)
pip install -r requirements.txt
python -m app.main
```
Open [http://localhost:8000/docs](http://localhost:8000/docs) for the interactive Swagger API documentation.
