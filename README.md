# FleetCore Enterprise — Vehicle Rental Management Platform

![Complete vehicle rental flow](docs/vehicle-rental-complete-flow.png)

FleetCore is a locally runnable, enterprise-style vehicle rental application covering passenger vehicles, two-wheelers, commercial fleets, buses, construction equipment, agricultural vehicles and recreational vehicles.

The repository contains:

- **React + TypeScript + Vite** management UI
- **FastAPI + SQLAlchemy** REST API
- **SQLite** local database with zero external database setup
- HMAC-signed access tokens and PBKDF2 password hashing
- Backend-enforced **role-based access control**
- Tenant and organisation-aware data filtering
- Vehicle, category, branch, booking, payment, inspection, maintenance and support workflows
- Operational modules for drivers, fleet partners, corporate accounts, dispatch, insurance claims, fines, roadside assistance, documents, compliance, fuel/charging, notifications, loyalty, GPS and vehicle retirement
- Immutable audit records for sensitive changes
- Seed data for demonstration and development
- Swagger and ReDoc API documentation
- Docker Compose and Windows/Linux startup scripts

> **Engineering scope:** This is a complete runnable enterprise starter/reference application. Core transactional modules use dedicated database models and APIs. Wider domains such as insurance, fines, telematics and compliance use a flexible operational-record module so they run end to end while remaining easy to replace with dedicated services as the product grows.

---

## 1. Architecture

```text
React Web Application
        │
        │ HTTPS / JSON / Bearer token
        ▼
FastAPI API Gateway Layer
        │
        ├── Authentication and RBAC
        ├── User and branch management
        ├── Fleet and vehicle categories
        ├── Booking state machine
        ├── Payments and refunds
        ├── Pickup/return inspections
        ├── Maintenance work orders
        ├── Support tickets
        ├── Enterprise operational domains
        ├── Analytics
        └── Audit trail
        │
        ▼
SQLAlchemy Data Layer
        │
        ▼
SQLite for local development
(PostgreSQL-ready through DATABASE_URL)
```

### Backend structure

```text
apps/api/app/
├── core/              # Configuration, token security, RBAC matrix
├── routers/           # Versioned REST controllers
├── services/          # Pricing and audit business services
├── db.py              # SQLAlchemy engine and session
├── models.py          # Persistent domain models
├── schemas.py         # API request and response contracts
├── dependencies.py    # Authentication and permission guards
├── main.py            # FastAPI application composition
└── seed.py            # Idempotent demonstration data
```

### Frontend structure

```text
apps/web/src/
├── components/        # Tables, status tags, modal, page header
├── context/           # Authentication state and permission helper
├── layout/            # Role-aware application shell
├── lib/               # API client and formatting helpers
├── pages/             # Dashboard and module screens
├── App.tsx            # Protected route map
└── styles.css         # Responsive enterprise design system
```

---

## 2. Supported vehicle types

The seeded system demonstrates bicycles, electric scooters, motorcycles, hatchbacks, sedans, luxury SUVs, cargo vans, heavy trucks, tourist buses, excavators, tractors and camper vans. New categories can be added without code changes.

Typical additional categories include ambulances, refrigerated trucks, cranes, forklifts, harvesters, ATVs, golf carts, limousines, caravans and specialist fleet assets.

---

## 3. Role-based access control

The UI hides modules that a role cannot use, but the API remains the source of truth. Every protected endpoint executes a backend permission check. A user attempting a restricted API call receives `403 Forbidden`.

### Seeded roles

| Role | Main responsibility |
|---|---|
| `system_admin` | Full organisation configuration and control |
| `branch_manager` | Branch operations, fleet, bookings and support |
| `reservation_agent` | Customer bookings and reservation support |
| `fleet_manager` | Vehicles, maintenance and operational records |
| `inspection_officer` | Pickup, return and readiness inspections |
| `maintenance_technician` | Maintenance work orders and completion |
| `finance_officer` | Payments, refunds and financial operations |
| `support_agent` | Support, breakdown and customer cases |
| `driver` | Assigned rentals, dispatch and support records |
| `vehicle_owner` | Owned vehicles, payouts and maintenance visibility |
| `corporate_admin` | Corporate bookings, users and billing visibility |
| `customer` | Search, own bookings, own payments and support |
| `auditor` | Read-only operational, financial and audit visibility |

The central permission matrix is in:

```text
apps/api/app/core/rbac.py
```

Add a permission to a role there, then expose the matching navigation item in `AppLayout.tsx`.

---

## 4. Booking state machine

Supported booking actions enforce valid transitions:

```text
payment_pending
      │ confirm / payment
      ▼
confirmed
      │ assign vehicle
      ▼
vehicle_assigned
      │ mark ready
      ▼
ready_for_pickup
      │ start rental
      ▼
rental_active
      │ request return
      ▼
return_due
      │ complete
      ▼
completed
```

Cancellation and no-show paths are permitted only from valid pre-rental states. Vehicle status updates happen within the same database transaction.

Price calculation currently uses:

```text
Base amount = category daily rate × billable days
Tax = 18% of base amount
Rental total = base amount + tax
Security deposit = category deposit amount
```

The pricing service is isolated in `services/pricing.py` so demand pricing, seasonal rules, corporate contracts and coupons can be introduced safely.

---

## 5. Local setup — Windows

### Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer
- npm 10 or newer

### One-command startup

Open Command Prompt or PowerShell in the project root:

```bat
scripts\start-local.bat
```

The script will:

1. Create `.venv`
2. Install Python dependencies
3. Seed SQLite data
4. Start FastAPI on port `8000`
5. Install frontend dependencies
6. Start Vite on port `5173`

Open:

- Web application: `http://localhost:5173`
- Swagger API: `http://localhost:8000/docs`
- ReDoc API: `http://localhost:8000/redoc`
- Health endpoint: `http://localhost:8000/health`

### Manual Windows setup

Terminal 1:

```bat
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
cd apps\api
python -m app.seed
uvicorn app.main:app --reload --port 8000
```

Terminal 2:

```bat
cd apps\web
npm install
npm run dev
```

---

## 6. Local setup — Linux/macOS

```bash
chmod +x scripts/start-local.sh
./scripts/start-local.sh
```

Manual setup:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd apps/api
python -m app.seed
uvicorn app.main:app --reload --port 8000
```

In another terminal:

```bash
cd apps/web
npm install
npm run dev
```

---

## 7. Demo accounts

Every seeded account uses this password:

```text
Demo@123
```

| Role | Email |
|---|---|
| System administrator | `admin@rental.local` |
| Branch manager | `branch@rental.local` |
| Reservation agent | `agent@rental.local` |
| Fleet manager | `fleet@rental.local` |
| Inspection officer | `inspection@rental.local` |
| Maintenance technician | `maintenance@rental.local` |
| Finance officer | `finance@rental.local` |
| Support agent | `support@rental.local` |
| Driver | `driver@rental.local` |
| Vehicle owner | `owner@rental.local` |
| Corporate administrator | `corporate@rental.local` |
| Customer | `customer@rental.local` |
| Auditor | `auditor@rental.local` |

Use different accounts to verify that menu visibility and API permissions change correctly.

---

## 8. API modules

All business routes use the `/api/v1` prefix.

| Module | Representative routes |
|---|---|
| Authentication | `POST /auth/login`, `GET /auth/me` |
| Users and RBAC | `GET/POST /users`, `GET /users/roles` |
| Branches | `GET/POST /branches` |
| Categories | `GET/POST /fleet/categories` |
| Vehicles | `GET/POST /fleet/vehicles`, `PATCH /fleet/vehicles/{id}` |
| Bookings | `GET/POST /bookings`, `POST /bookings/{id}/actions` |
| Payments | `GET/POST /payments`, `POST /payments/{id}/refund` |
| Inspections | `GET/POST /inspections` |
| Maintenance | `GET/POST /maintenance`, `PATCH /maintenance/{id}` |
| Support | `GET/POST /support`, `PATCH /support/{id}` |
| Enterprise domains | `GET/POST /operations/{domain}` |
| Dashboard | `GET /dashboard` |
| Analytics | `GET /analytics/overview` |
| Audit | `GET /audit` |

Open Swagger to inspect complete request and response schemas.

---

## 9. Operational domains

The generic operational record service supports these running modules:

```text
drivers
vehicle-owners
corporate-accounts
dispatch
insurance-claims
fines-tolls
roadside-assistance
documents
compliance
fuel-charging
notifications
loyalty-coupons
gps-telematics
resale-retirement
```

Each record contains a domain, reference, title, status, optional owner and JSON payload. This is useful for rapid enterprise delivery while requirements are still changing. Mature high-volume domains should later be extracted into dedicated tables or microservices.

---

## 10. Database configuration

Local default:

```env
DATABASE_URL=sqlite:///./vehicle_rental.db
```

For PostgreSQL, install a PostgreSQL driver and change the environment variable, for example:

```env
DATABASE_URL=postgresql+psycopg://rental_user:secure_password@localhost:5432/vehicle_rental
```

For production, introduce Alembic migrations before changing schemas.

---

## 11. Environment configuration

Copy the application-specific examples:

```bash
cp apps/api/.env.example apps/api/.env
cp apps/web/.env.example apps/web/.env
```

Important settings:

```env
SECRET_KEY=replace-with-a-long-random-secret
ACCESS_TOKEN_MINUTES=720
DATABASE_URL=sqlite:///./vehicle_rental.db
CORS_ORIGINS=http://localhost:5173
VITE_API_URL=http://localhost:8000/api/v1
```

Never commit a real production secret.

---

## 12. Automated tests

From the root after creating the environment:

```bash
cd apps/api
pytest -q
```

The included test verifies:

- Health endpoint
- Seeded authentication
- Admin dashboard access
- Fleet endpoint access
- Customer denial from the protected user-management endpoint

---

The repository also includes `.github/workflows/ci.yml`, which runs backend tests and a frontend production build on pushes and pull requests.

---

## 13. Docker

```bash
docker compose up --build
```

Then open:

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`

The Docker configuration persists SQLite data in a named volume.

---

## 14. Production hardening checklist

Before production deployment:

1. Replace the development secret and rotate it through a secret manager.
2. Use PostgreSQL and Alembic migrations.
3. Put the API behind TLS and a reverse proxy.
4. Add refresh-token rotation, token revocation and MFA for privileged roles.
5. Store KYC documents and inspection media in encrypted object storage.
6. Add antivirus scanning and strict upload limits.
7. Integrate a payment provider using signed webhooks and idempotency keys.
8. Add distributed caching and rate limiting through Redis.
9. Add background jobs for reminders, expiry checks, fines and reconciliation.
10. Use structured logs, tracing, metrics, alerting and centralised error reporting.
11. Add row-level tenant tests and branch-scope rules for every sensitive route.
12. Add maker-checker approval for large refunds, write-offs and vehicle retirement.
13. Add a privacy retention policy for GPS, identity and customer records.
14. Run dependency, container, SAST and DAST security scans in CI.

---

## 15. Recommended next service boundaries

At higher scale, split these domains first:

- Identity and access
- Fleet inventory
- Booking and availability
- Pricing and promotions
- Payments and ledger
- Telematics ingestion
- Dispatch optimisation
- Notifications
- Reporting and warehouse

Use events such as `BookingConfirmed`, `VehicleAssigned`, `RentalStarted`, `VehicleReturned`, `DamageReported`, `PaymentCaptured` and `MaintenanceCompleted` to avoid tight service coupling.

---

## 16. Important design decisions

- **Backend permissions are authoritative.** UI hiding is only a usability feature.
- **Passwords use PBKDF2-HMAC-SHA256.** Plaintext passwords are never stored.
- **Tokens are signed.** The implementation uses standard-library HMAC to keep local setup small.
- **Tenant IDs are applied to business queries.** This prevents accidental cross-organisation reads.
- **Booking transitions are explicit.** Invalid state changes return `409 Conflict`.
- **Vehicle status changes are transactional.** Booking and fleet availability remain consistent.
- **Audit events are written with business changes.** This supports investigation and compliance.
- **SQLite is for local development.** PostgreSQL is the intended production database.

---

## 17. Resetting the local database

Stop the API and delete:

```text
apps/api/vehicle_rental.db
```

Then run:

```bash
cd apps/api
python -m app.seed
```

This recreates all schema and sample data.

---

## 18. Licence and usage

This project is provided as an educational and product-development starter. Review legal, taxation, insurance, KYC, privacy and transport requirements for every country or region where it will operate.
