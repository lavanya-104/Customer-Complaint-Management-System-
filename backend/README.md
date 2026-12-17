# GoodSpace Ecosystem — Canonical Unified Backend

Modular, production-ready FastAPI backend connecting both the **GoodSpace Customer Storefront** and the **ResolveAI Admin Dashboard** to a single PostgreSQL 18 database (`goodspace_db`).

---

## 1. Quickstart (Windows PowerShell)

### Step 1: Database Setup & Idempotent Seeding
The backend uses PostgreSQL 18 on `localhost:5432` with database `goodspace_db`.
Ensure `backend/.env` contains your local PostgreSQL connection string:
```ini
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/goodspace_db
JWT_SECRET_KEY=your_secure_random_jwt_secret_key
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

Run the database setup script. This script connects to PostgreSQL 18, validates schemas, and safely inserts only missing records (idempotent):
```powershell
python backend/init_db.py
```
> [!NOTE]
> Running `python backend/init_db.py` multiple times is 100% idempotent. It checks existence using stable IDs and emails and will never create duplicate customers, orders, or complaints.

### Step 2: Start the Canonical Backend Server
```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
Interactive API documentation:
- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
- **Health Check**: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

---

## 2. Starting the Frontend Applications

### A. GoodSpace Customer Storefront
```powershell
cd GoodSpace\Goodspace
npm install
npm run dev
```
- Runs on: `http://localhost:5173`
- Environment config (`GoodSpace/Goodspace/.env`): `VITE_API_BASE_URL=http://localhost:8000/api`

### B. ResolveAI Admin Dashboard
```powershell
cd ResolveAI\frontend
npm install
npm run dev
```
- Runs on: `http://localhost:5174` (or next available port)
- Environment config (`ResolveAI/frontend/.env`): `VITE_API_BASE_URL=http://localhost:8000/api`

---

## 3. Seeded Accounts & Test Credentials

All seeded customer and administrator accounts are stored in the PostgreSQL database with bcrypt-hashed passwords.

### Customer Accounts (GoodSpace Storefront)
20 fictional customer accounts (`CUST-1001` through `CUST-1020`) with linked orders and complaints:

| Customer Name | Email | Password | Tier | Seeded Complaints |
| :--- | :--- | :--- | :--- | :--- |
| **Aarav Sharma** | `aarav.sharma@example.com` | `CustomerPass123!` | Platinum | 2 (`CMP-2026-8801`, `CMP-2026-8819`) |
| **Ananya Patel** | `ananya.patel@example.com` | `CustomerPass123!` | Gold | 2 (`CMP-2026-8802`, `CMP-2026-8820`) |
| **Rohan Mehta** | `rohan.mehta@example.com` | `CustomerPass123!` | Platinum | 2 (`CMP-2026-8804`, `CMP-2026-8822`) |
| **Priya Shah** | `priya.shah@example.com` | `CustomerPass123!` | Standard | 2 (`CMP-2026-8803`, `CMP-2026-8821`) |
| **Arjun Verma** | `arjun.verma@example.com` | `CustomerPass123!` | Gold | 2 (`CMP-2026-8805`, `CMP-2026-8823`) |
| *(+ 15 additional)* | `*@example.com` | `CustomerPass123!` | Various | 1–3 each |

### Administrator Accounts (ResolveAI Dashboard)
| Admin Name | Email | Password | Role / Department |
| :--- | :--- | :--- | :--- |
| **Ananya Mehta** | `ananya.mehta@goodspace.eco` | `AdminPass123!` | `admin` (Customer Experience & Trust) |
| **Rajesh Sharma** | `admin@goodspace.com` | `Admin@12345` | `admin` (Platform Administration) |

---

## 4. Live API Features vs. NLP Integration Boundaries

### Live Database-Backed Operations (PostgreSQL 18 Source of Truth)
- **User Authentication & Profiles**: JWT-based authentication via `POST /api/auth/login`, `POST /api/auth/register`, and `GET /api/auth/me`.
- **Catalogue Browsing**: 50 authentic products seeded from `catalogue_seed.json` across 5 categories (`GET /api/products`).
- **Order Management**: 18 realistic orders with relational order items (`GET /api/orders`, `GET /api/orders/{id}`).
- **Complaint Submission & Tracking**: Real customer complaint creation (`POST /api/complaints`), single-ticket retrieval (`GET /api/complaints/{id}`), and customer complaint history (`GET /api/complaints` and `GET /api/complaints/my`).
- **Customer Isolation Security**: A customer can strictly ONLY view their own orders and complaints. Attempting to view another customer's record or admin endpoints returns `403 Forbidden`.
- **CRM Directory**: Complete customer profiles and lifetime metrics (`GET /api/customers`, admin only).
- **Dynamic KPI & Chart Analytics**: Real-time aggregation of complaint counts, resolution percentages, category distributions, and sentiment ratios directly from PostgreSQL tables (`GET /api/analytics/overview`).
- **Ticket Lifecycle Mutations**: Status updates, priority adjustments, and internal staff notes (`PATCH /api/complaints/{id}`, `POST /api/complaints/{id}/notes`).

### AI/NLP Capabilities Status
- **Triage & Prediction Baseline**: The system currently generates rule-based baseline triage (`is_simulated: True`, model version `"ResolveAI NLP Baseline (Seeded)"`).
- **Voice of Customer (VoC)**: Topic trends and keyword clouds are synthesized from seeded and submitted complaint text (`GET /api/analytics/voc`).
- **Main NLP Pipeline Integration**: The repository is now fully prepared for the main NLP/ML pipeline integration. Fine-tuned RoBERTa/DistilRoBERTa classification models and vector similarity embeddings will replace the rule-based baseline without breaking frontend contracts.

---

## 5. Automated Tests

Run the full pytest suite (67 tests passing):
```powershell
python -m pytest backend/tests
```
Included test suites:
- `test_health.py`: Health probes & database connectivity.
- `test_auth.py`: User registration, login, JWT validation, and password security.
- `test_products.py`: Product catalogue filtering, pagination, and inventory.
- `test_orders.py`: Order placement, items validation, and customer ownership.
- `test_complaints.py`: Complaint submission, customer isolation, and status workflows.
- `test_customers.py`: CRM directory and customer 360 lookup.
- `test_analytics.py`: Operational KPIs and dynamic aggregation.
- `test_ai_and_notes.py`: AI triage records and internal investigation notes.
- `test_seed.py`: **Seed idempotency test** verifying that rerunning seeding creates 0 duplicates.

---

## 6. Verified Data Quality Audit & ML Ground-Truth Limitations

### Verified PostgreSQL 18 Row Counts
- **Users**: 22 (2 Admins, 20 Customers)
- **CRM Profiles**: 20 (100% linked to customer user accounts)
- **Products**: 50 (across 5 core categories)
- **Orders**: 18 (all order totals match item quantity × unit price sums)
- **Order Items**: 24 (all referencing valid catalogue products)
- **Complaints**: 36 (all referencing valid customers, orders, and products)
- **Internal Notes**: 30 (29 seeded + 1 live verified note; 100% referencing valid complaints)
- **AI Triage Baseline Predictions**: 36 (100% flagged with `is_simulated = True`)

### Ground-Truth Label Distribution for NLP Evaluation
- **Categories**:
  - `Product Quality`: 15 (41.7%)
  - `Delivery`: 8 (22.2%)
  - `Refund`: 4 (11.1%)
  - `Customer Support`: 4 (11.1%)
  - `Payment`: 3 (8.3%)
  - `Order Cancellation`: 2 (5.6%)
- **Sentiments**:
  - `Negative`: 15 (41.7%)
  - `Neutral`: 13 (36.1%)
  - `Positive`: 8 (22.2%)
- **Priorities**:
  - `Medium`: 14 (38.9%)
  - `High`: 11 (30.6%)
  - `Low`: 8 (22.2%)
  - `Urgent`: 3 (8.3%)

### Known Dataset Limitations for Main Pipeline
1. **Class Imbalance**: Categories `Product Quality` and `Delivery` account for 64% of total complaints, while `Order Cancellation` (2) and `Payment` (3) have low support. Evaluation strategies should apply stratified K-fold cross-validation or synthetic few-shot bootstrapping for the minority classes.
2. **Confidence Scores**: Baseline confidence scores are rule-generated heuristics (`is_simulated = True`) and should not be used as baseline accuracy benchmarks against real transformer probabilities.

