# GoodSpace Ecosystem

Unified Monorepo for the **GoodSpace AI-Powered Customer Complaint Management & Intelligence System**.

PostgreSQL 18 is the single source of truth across the entire ecosystem.

---

## Architecture & Project Structure

```text
Goodspace_Ecosystem/
│
├── backend/                    # Canonical Unified Backend (FastAPI + SQLAlchemy 2.0 + Psycopg 3 + PostgreSQL 18)
│   ├── app/
│   │   ├── api/v1/             # Modular API controllers (auth, products, orders, complaints, analytics, crm)
│   │   ├── core/               # Configuration, security (bcrypt, JWT), permissions
│   │   ├── db/                 # Database session & idempotent seeding routines
│   │   ├── models/             # SQLAlchemy ORM models (Product, User, Customer, Order, Complaint, Note, AI)
│   │   ├── schemas/            # Pydantic validation schemas with dual-frontend casing
│   │   ├── services/           # Business logic & dynamic PostgreSQL aggregation services
│   │   └── main.py             # FastAPI entrypoint, lifespan startup, CORS
│   ├── init_db.py              # Safe, idempotent database setup & seed utility
│   └── tests/                  # Automated pytest suite (67 tests passing)
│
├── GoodSpace/                  # Customer Storefront Application
│   └── Goodspace/              # React 19 + Vite + Tailwind CSS Storefront
│       └── src/pages/          # Login, Register, Product Catalog, Orders, Raise Complaint, Complaint History
│
├── ResolveAI/                  # Admin & CX Intelligence Platform
│   └── frontend/               # React 19 + Vite + Lucide + Recharts Admin Dashboard
│       └── src/pages/          # Overview KPIs, Complaints Directory, Detail & Triage, CRM Directory, VoC
│
└── README.md                   # Ecosystem master guide
```

---

## Quickstart

### 1. Database Initialization & Seeding
From the workspace root, run the idempotent database initialization script:
```powershell
python backend/init_db.py
```
This initializes the PostgreSQL 18 database `goodspace_db` and seeds:
- 50 authentic catalog products across 5 home living collections
- 2 default administrator accounts
- 20 realistic fictional customer accounts with linked CRM profiles
- 18 relational customer orders with 24 real items and calculated totals
- 36 realistic customer complaints with status workflows, internal notes, and baseline AI triage

### 2. Start Canonical Backend
```powershell
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```
Swagger UI available at: [http://localhost:8000/docs](http://localhost:8000/docs)

### 3. Start GoodSpace Customer Storefront
```powershell
cd GoodSpace\Goodspace
npm install
npm run dev
```
Available at: [http://localhost:5173](http://localhost:5173)

### 4. Start ResolveAI Admin Dashboard
```powershell
cd ResolveAI\frontend
npm install
npm run dev
```
Available at: [http://localhost:5174](http://localhost:5174)

---

## Test Credentials

### Customer Login (GoodSpace Storefront)
- **Email**: `aarav.sharma@example.com` (or any of the 20 seeded test accounts `*@example.com`)
- **Password**: `CustomerPass123!`

### Administrator Login (ResolveAI Dashboard)
- **Email**: `ananya.mehta@goodspace.eco`
- **Password**: `AdminPass123!`
- *(Alternate)*: `admin@goodspace.com` / `Admin@12345`

---

## Testing & Verification

Run the complete backend test suite:
```powershell
python -m pytest backend/tests
```
All 67 tests passing, verifying authentication, customer isolation, catalogue browsing, orders, complaint status transitions, dynamic analytics, and seed idempotency.
