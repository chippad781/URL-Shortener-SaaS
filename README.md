# LinkSnip — URL Shortener SaaS

A production-grade URL shortener built as a portfolio project demonstrating
full-stack engineering, system design, Redis caching, and deployment.

**Stack:** React + Vite · Django REST Framework · PostgreSQL · Redis · Docker · JWT Auth

---

## Quick start (Docker)

```bash
git clone <repo>
cd url-shortener
cp .env.example .env          # edit SECRET_KEY at minimum
docker compose up --build
```

- Frontend: http://localhost:5173
- API: http://localhost:8000/api/v1/
- Health: http://localhost:8000/api/v1/health/

---

## Local development (without Docker)

**Backend**

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Requires local Postgres + Redis, or use Docker for just those:
# docker compose up db redis -d

cp ../.env.example .env
python manage.py migrate
python manage.py runserver
```

**Frontend**

```bash
cd frontend
npm install
npm run dev
```

---

## Running tests

```bash
cd backend
pytest                          # runs all tests, shows coverage
pytest apps/urls_app/           # single app
pytest -k "test_create"         # filter by name
```

```bash
cd frontend
npm test
```

---

## Project structure

```
url-shortener/
├── backend/
│   ├── config/settings/       # base / development / production
│   ├── apps/
│   │   ├── authentication/    # register, login, JWT, profile
│   │   ├── urls_app/          # URL CRUD, redirect, service layer
│   │   └── analytics/         # click tracking, aggregations
│   └── core/                  # cache helpers, exceptions, pagination, throttling
├── frontend/
│   └── src/
│       ├── api/               # axios client + JWT interceptors
│       ├── context/           # AuthContext
│       ├── hooks/             # useUrls, useAnalytics
│       ├── components/        # UI primitives, forms, layout
│       └── pages/             # Login, Register, Dashboard, Analytics
├── nginx/nginx.conf
├── docker-compose.yml
└── .env.example
```

---

## API reference

### Authentication

| Method | Endpoint | Auth |
|--------|----------|------|
| POST | /api/v1/auth/register | Public |
| POST | /api/v1/auth/login | Public |
| POST | /api/v1/auth/refresh | Public |
| GET/PATCH | /api/v1/auth/profile | JWT |

### URLs

| Method | Endpoint | Auth |
|--------|----------|------|
| GET | /api/v1/urls/ | JWT |
| POST | /api/v1/urls/ | JWT |
| GET | /api/v1/urls/{id}/ | JWT |
| PUT | /api/v1/urls/{id}/ | JWT |
| DELETE | /api/v1/urls/{id}/ | JWT |

### Analytics

| Method | Endpoint | Auth |
|--------|----------|------|
| GET | /api/v1/analytics/{url_id}/ | JWT |
| GET | /api/v1/analytics/top-urls/ | JWT |

### Public

| Method | Endpoint |
|--------|----------|
| GET | /{short_code} — redirect |
| GET | /api/v1/health/ |

---

## Deployment

### Backend → Render

1. Create a new **Web Service** pointing to the `backend/` directory.
2. Set **Build command:** `pip install -r requirements.txt && python manage.py migrate`
3. Set **Start command:** `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`
4. Add environment variables (see below).

### Database → Neon PostgreSQL

1. Create a Neon project → copy the connection string.
2. Set `DATABASE_URL=postgresql://user:pass@host/db?sslmode=require`

### Redis → Upstash

1. Create an Upstash Redis database → copy the TLS URL.
2. Set `REDIS_URL=rediss://:token@host:6380`

### Frontend → Vercel

1. Import the repo, set **Root Directory** to `frontend`.
2. Set `VITE_API_URL=https://your-backend.onrender.com`

### Required environment variables (production)

```bash
SECRET_KEY=<long-random-string>
DEBUG=False
ALLOWED_HOSTS=your-backend.onrender.com
DATABASE_URL=postgresql://...
REDIS_URL=rediss://...
CORS_ALLOWED_ORIGINS=https://your-app.vercel.app
BASE_URL=https://your-backend.onrender.com
```

---

## Architecture decisions (interview talking points)

### Why a service layer?
Views handle HTTP concerns only — parsing, auth, serialization, response codes.
All business logic (`create_short_url`, `get_url_for_redirect`, etc.) lives in
`services.py`. This makes the logic testable without spinning up HTTP and keeps
views thin.

### Redis caching strategy
- **Redirect path (`url:{short_code}`):** 24h TTL. This is the hottest path — every
  redirect hits it. Cache miss falls back to Postgres then re-warms the cache.
- **Analytics (`analytics:{url_id}`):** 5min TTL. Analytics are eventually consistent;
  a 5-minute stale window is acceptable and saves expensive aggregation queries.
- **Top URLs:** 10min TTL, scoped per user.
- **Cache invalidation:** Explicit `cache.delete()` on every PUT/DELETE, triggered from
  the service layer so it's impossible to forget it in a new view.
- **Failure mode:** `IGNORE_EXCEPTIONS=True` in django-redis means Redis going down
  silently falls back to Postgres — no 500s.

### Why async click recording?
Redirects are latency-sensitive. Writing a ClickEvent (+ optional IP geolookup over
the network) would add 50–200ms to every redirect. Instead, `threading.Thread` fires
and forgets. For a production system with high traffic, this would be replaced by a
Celery task queue backed by Redis.

### Rate limiting
DRF throttle classes backed by Redis counters:
- `URLCreateThrottle`: 20/hour per user — prevents abuse, not a real bottleneck
- `RedirectThrottle`: 200/min per IP — protects redirect endpoint from scraping
- `LoginThrottle`: 10/min per IP — brute-force protection

### Short code generation
`secrets.choice()` (cryptographically random) over a 62-char alphabet (a–z, A–Z, 0–9).
At length 7 that's 62^7 ≈ 3.5 trillion combinations — effectively no collision risk
in practice. Up to 5 retry attempts on collision before raising.

### JWT access/refresh split
Access token: 15-minute lifetime, sent in `Authorization: Bearer` header.
Refresh token: 7-day lifetime, used only to obtain new access tokens.
The axios interceptor transparently refreshes on 401 — users don't notice token expiry.

### Database indexes
- `short_code` — unique + B-tree index, used on every redirect
- `(user, -created_at)` — covers the URL list query
- `(url, -clicked_at)` — covers analytics time-series queries
- `(is_active, expires_at)` — covers filtering active/expired URLs
