# ResolveAI Backend — Complaint Intelligence Service

FastAPI REST API powering the **ResolveAI Customer Complaint Management System (CCMS)**.

## Architecture

- **Framework**: FastAPI (Asynchronous Python 3.10+)
- **Database ORM**: SQLAlchemy 2.0 Declarative Models
- **Data Validation**: Pydantic v2
- **Authentication**: JWT (JSON Web Tokens) with PBKDF2 Password Hashing
- **AI/NLP Service**: Modular triage engine with pluggable model adapters

---

## Quickstart

### 1. Set Up Environment
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Default database configuration uses zero-config SQLite (`resolveai.db`). To connect PostgreSQL:
```ini
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/resolveai_db
```

### 3. Run Application
```bash
python -m app.main
```
or via Uvicorn CLI:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## Interactive API Documentation
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **Health Check**: [http://localhost:8000/api/health](http://localhost:8000/api/health)

---

## Seed Database Credentials

### Administrator Accounts (ResolveAI Dashboard)
- **Email**: `ananya.mehta@goodspace.eco`
- **Password**: `AdminPass123!`
- *(Alternate)*: `admin@goodspace.com` / `Admin@12345`

### Customer Accounts (GoodSpace Storefront)
- **Email**: `aarav.sharma@example.com` (or any seeded test customer)
- **Password**: `CustomerPass123!`

---

## API Endpoints Overview

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/auth/login` | Authenticate admin user & retrieve JWT token |
| `GET` | `/api/auth/me` | Retrieve profile of authenticated user |
| `GET` | `/api/complaints` | Filter, search, and paginate complaints |
| `POST` | `/api/complaints` | Create complaint & trigger NLP pre-triage |
| `GET` | `/api/complaints/{id}` | Retrieve complaint details, notes, and AI diagnosis |
| `PATCH` | `/api/complaints/{id}` | Update status, priority, category, or resolution |
| `POST` | `/api/complaints/{id}/notes` | Append internal investigation note |
| `GET` | `/api/customers` | List customers with dispute statistics |
| `GET` | `/api/customers/{id}` | Retrieve 360 customer profile |
| `GET` | `/api/analytics/overview` | KPI counts, volume trends, sentiment distribution |
| `GET` | `/api/analytics/voc` | Voice of Customer keywords & defect clusters |
| `POST` | `/api/ai/analyze` | NLP sentiment, priority, and entity extraction |
