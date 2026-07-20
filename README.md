# Energy Usage Analytics Service

Production-ready, microservices-based REST API service built with Django 5.x, Django REST Framework, PostgreSQL, Docker, Redis, Celery, Pandas, and NumPy for energy generation and consumption analytics.

---

## 🏗️ System Architecture

```
+-----------------------------------------------------------------------------------+
|                                  CLIENT (Postman / HTTP)                          |
+------------------------------------------------+----------------------------------+
                                                 |
                                                 v
+------------------------------------------------+----------------------------------+
|                            DJANGO REST FRAMEWORK (DRF)                            |
|  [Sites API]    [Readings API]     [Upload CSV API]      [Analytics APIs]         |
+---------------------+-------------------+---------------------+-------------------+
                      |                   |                     |
          Read/Write  |                   | Dispatch Async Job  | Compute Analytics
                      v                   v                     v
              +---------------+   +---------------+     +---------------+
              |  POSTGRESQL   |   |  REDIS BROKER |     | PANDAS/NUMPY  |
              |   DATABASE    |   +-------+-------+     | ENGINE        |
              +---------------+           |             +---------------+
                                          v
                                  +---------------+
                                  | CELERY WORKER |
                                  +---------------+
```

---

## 🛠️ Technology Stack

- **Framework**: Django 5.x & Django REST Framework (DRF)
- **Database**: PostgreSQL 15 (Alpine)
- **Containerization**: Docker & Docker Compose
- **Async Processing**: Celery & Redis 7 (Broker & Result Backend)
- **Analytics & Math Engine**: Pandas & NumPy (Vector calculations)
- **Filtering & Pagination**: `django-filter`, `SearchFilter`, `OrderingFilter`, `StandardResultsSetPagination`
- **Logging**: Dual output (Console + persistent file `logs/app.log`)

---

## 📁 Folder Structure

```
Solar_Backend/
├── config/                  # Django project configuration & central middleware
│   ├── settings.py          # Main settings (PostgreSQL, Celery, DRF, Logging)
│   ├── urls.py              # Root URL router
│   ├── celery.py            # Celery app initialization
│   ├── exceptions.py        # Centralized exception handler
│   └── pagination.py        # Custom DRF pagination
├── apps/                    # Modular Django applications
│   ├── sites/               # Site management CRUD API
│   ├── readings/            # Energy readings & CSV upload API
│   ├── analytics/           # Daily & Monthly Pandas/NumPy analytics engine
│   └── jobs/                # Async CSV upload job tracking API
├── logs/                    # Persistent app log directory (app.log)
├── postman/                 # Postman collection
│   └── Energy_Analytics_API.postman_collection.json
├── sample_readings.csv      # Sample energy reading CSV file
├── Dockerfile               # Web & Celery container definition
├── docker-compose.yml       # Multi-container orchestration (web, db, redis, celery)
├── entrypoint.sh            # Auto database migration & startup script
├── .env.example             # Environment variables template
└── README.md                # Project documentation
```

---

## ⚙️ Environment Variables

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Default configuration inside `.env`:

```env
SECRET_KEY=django-insecure-energy-analytics-super-secret-key-2026
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,web

POSTGRES_DB=solar_analytics_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=db
POSTGRES_PORT=5432

REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0
```

---

## 🚀 Quickstart with Docker Compose

Ensure Docker and Docker Compose are installed on your machine.

### 1. Build and Start Services

```bash
docker-compose up --build
```

This single command will spin up 4 containers:
1. `solar_postgres_db`: PostgreSQL 15 database
2. `solar_redis_broker`: Redis in-memory broker
3. `solar_django_web`: Django REST API server listening at `http://localhost:8000/`
4. `solar_celery_worker`: Celery background worker process

### 2. Verify Container Status

```bash
docker-compose ps
```

### 3. View Live Logs

```bash
# Web application logs
docker-compose logs -f web

# Celery background worker logs
docker-compose logs -f celery
```

---

## 📡 API Reference & Endpoints

### 1. Sites Management (`/api/sites/`)
- `POST /api/sites/` - Create a new site
- `GET /api/sites/` - List sites (Supports `search`, `ordering`, `page`)
- `GET /api/sites/<id>/` - Retrieve site details
- `PUT/PATCH /api/sites/<id>/` - Update site
- `DELETE /api/sites/<id>/` - Delete site

#### Sample Request (`POST /api/sites/`):
```json
{
  "name": "Solar Plant Alpha",
  "utility": "Green Energy Co",
  "address": "100 Renewable Way, Sector 5",
  "site_code": "ALPHA-01",
  "location": "California",
  "capacity_kw": 500.00
}
```

---

### 2. Energy Readings & CSV Upload (`/api/readings/`)
- `POST /api/readings/upload/` - Upload CSV file asynchronously (returns `job_id`)
- `GET /api/readings/` - List energy readings (Filter by `site`, `timestamp__gte`, `timestamp__lte`)

#### CSV Upload Workflow:
1. Send multipart/form-data request with file `sample_readings.csv` to `POST /api/readings/upload/`.
2. Response returns HTTP `202 Accepted` with a tracking `job_id`:
```json
{
  "success": true,
  "message": "CSV file upload initiated successfully. Processing in background.",
  "job_id": "a5e8f492-94b1-4c2d-8f23-019a5b6c7d8e",
  "status": "PENDING",
  "check_status_url": "/api/jobs/a5e8f492-94b1-4c2d-8f23-019a5b6c7d8e/"
}
```

---

### 3. Job Status Monitoring (`/api/jobs/`)
- `GET /api/jobs/<job_id>/` - Retrieve asynchronous CSV processing status and progress

#### Response (`GET /api/jobs/<job_id>/`):
```json
{
  "id": "a5e8f492-94b1-4c2d-8f23-019a5b6c7d8e",
  "status": "SUCCESS",
  "file_name": "sample_readings.csv",
  "total_rows": 20,
  "processed_rows": 20,
  "progress_percentage": 100.0,
  "error_message": null,
  "created_at": "2026-07-20T17:00:00Z",
  "completed_at": "2026-07-20T17:00:02Z"
}
```

---

### 4. Analytics & Statistical Calculations (`/api/analytics/`)
- `GET /api/analytics/daily/?site_id=1&start_date=2026-07-01&end_date=2026-07-20`
- `GET /api/analytics/monthly/?site_id=1&year=2026`

#### Computed Metrics (NumPy Vector Math):
- **Min**: Minimum energy value
- **Max**: Peak energy value
- **Mean**: Average energy value
- **Standard Deviation**: Energy variation standard deviation
- **Load Factor**: `Average Load / Peak Load` (`Mean / Max`)

---

## 📮 Postman Collection

Import `postman/Energy_Analytics_API.postman_collection.json` into Postman. Set environment variable `baseUrl` to `http://localhost:8000`.

---

## 🪵 Logging & Error Handling

- **Centralized Exception Handler**: Intercepts unhandled errors, formats structured JSON error payloads, and logs warning/error stack traces.
- **Log Files**: Application logs are recorded at `logs/app.log` and printed to Docker container `stdout`.

---

## 📝 Git Commit Strategy

1. `feat: initialize Django project structure, Docker files and core dependencies`
2. `feat: implement Site, EnergyReading, and UploadJob database models`
3. `feat: implement DRF serializers with custom validation logic`
4. `feat: implement async Celery CSV processing task with Pandas bulk ingestion`
5. `feat: implement Pandas and NumPy analytics calculation engine`
6. `feat: implement DRF ViewSets, filters, pagination, and centralized exception handler`
7. `docs: add README documentation, sample CSV, and Postman collection`

---

## ⚠️ Known Limitations & Future Improvements

1. **Authentication**: Authentication & JWT security can be integrated using `djangorestframework-simplejwt`.
2. **Multi-tenant isolation**: Sites can be grouped by enterprise organization accounts.
3. **Database Indexing**: Add timescaledb extension for hyper-optimized time-series partitioning on heavy scale (>100M rows).
