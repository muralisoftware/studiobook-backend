# ⚙️ StudioBook – Backend API

FastAPI-powered asynchronous backend server for studio scheduling, concurrency lock engine, payments, and client deliverables.

---

## 🛠️ Tech Stack & Requirements
- **Language**: Python 3.10+
- **Framework**: FastAPI + Uvicorn (ASGI)
- **Database**: PostgreSQL 17+ via asyncpg & SQLAlchemy 2.0
- **Authentication**: JWT (JSON Web Tokens) with Argon2/Bcrypt password hashing
- **Payments**: Razorpay sandbox integration ready

---

## 🚀 How to Run the Backend

### 1. Navigate & Activate Virtual Environment
```bash
cd /var/www/html/personal/StudioBook/backend

# Activate existing Python 3.10 venv
source venv/bin/activate
```

*(Optional: if installing from fresh clone)*:
```bash
pip install -r requirements.txt
```

### 2. Verify `.env` File
Make sure `/var/www/html/personal/StudioBook/backend/.env` contains your PostgreSQL settings:
```env
APP_NAME=StudioBook
APP_ENV=development
APP_DEBUG=true

# Database Connection (Async)
DATABASE_URL=postgresql+asyncpg://odoo:odoo@localhost:5432/studiobook

JWT_SECRET_KEY=studiobook-secret-key-change-in-production-2026
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

RAZORPAY_KEY_ID=rzp_test_sample
RAZORPAY_KEY_SECRET=rzp_test_secret
RAZORPAY_WEBHOOK_SECRET=rzp_webhook_secret

FRONTEND_URL=http://localhost:3000
```

### 3. Start the Server
```bash
# Direct runner (runs on port 8001 by default)
python app/main.py

# Or run with uvicorn CLI:
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

---

## 📖 API Documentation & Endpoints

Once started, open these in your browser:
- **Interactive Swagger UI**: [http://localhost:8001/docs](http://localhost:8001/docs)
- **ReDoc Interactive UI**: [http://localhost:8001/redoc](http://localhost:8001/redoc)
- **Health Check**: [http://localhost:8001/health](http://localhost:8001/health)

### Key Endpoints:
- `POST /api/v1/auth/login` - Obtain JWT access tokens
- `POST /api/v1/auth/register` - Create customer account
- `GET /api/v1/public/studio` - Studio details, currency, business hours
- `GET /api/v1/public/packages` - Available photoshoot packages
- `GET /api/v1/public/availability` - Real-time slot availability
- `POST /api/v1/bookings/hold` - 15-minute temporary slot concurrency lock
- `POST /api/v1/bookings` - Confirm booking with advance payment
- `GET /api/v1/admin/bookings` - Studio owner calendar & schedule
- `GET /api/v1/admin/metrics` - Financials, revenue, bookings stats

---

## 🔄 Re-seeding Test Data
To re-seed sample users, spaces, and packages:
```bash
cd /var/www/html/personal/StudioBook/backend
./venv/bin/python3 -c "import asyncio; from app.core.database import AsyncSessionLocal; from app.database.seed import seed_database; asyncio.run(seed_database(AsyncSessionLocal()))"
```
