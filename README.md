# FlashLink

A containerized URL-shortening REST API built with FastAPI, PostgreSQL, and Redis. Supports user authentication, Base62 short-code generation, click tracking, and fixed-window rate limiting.

**Live API Docs (Swagger UI):** https://flashlink-fyyi.onrender.com/docs  
*(Hosted on Render's free tier — the first request after inactivity may take ~30–50 seconds for a cold start.)*

---

## Key Features

* **Deterministic Base62 Shortening:** Encodes auto-incrementing PostgreSQL primary keys into compact Base62 short codes (`POST /shorten`), avoiding hash collisions and extra lookup queries.
* **Authentication & Authorization:** OAuth2 password flow with JWT (`HS256`) bearer tokens and `bcrypt` password hashing. Protected endpoints enforce ownership so users can only view or delete their own links.
* **Atomic Redis Rate Limiting:** Fixed-window rate limiter using Redis `INCR` and `EXPIRE` (`5 req/min` per IP on `/auth/login`, `10 req/min` per user on `/shorten`), returning `429 Too Many Requests` with a `Retry-After` header. Configured with Uvicorn proxy headers (`--proxy-headers`) for accurate client IP tracking behind Render's reverse proxy, and a fail-open fallback if Redis is unreachable.
* **Schema Migrations:** Managed with Alembic against Neon PostgreSQL.
* **Containerized & Reproducible:** Packaged with Docker (`python:3.13-slim`) and `uv` (`uv.lock`) for consistent builds across local development and Render deployment.

---

## Tech Stack

* **Backend:** Python 3.13, FastAPI, Uvicorn
* **Database & ORM:** PostgreSQL (Neon), SQLModel, SQLAlchemy, Alembic
* **Caching & Rate Limiting:** Redis / Valkey (Render Key Value)
* **Auth & Security:** OAuth2, PyJWT, bcrypt, Pydantic Settings
* **Tooling & Testing:** uv, Docker, Pytest

---

## API Endpoints

| Method | Endpoint | Auth Required | Rate Limit | Description |
| :--- | :--- | :---: | :---: | :--- |
| `POST` | `/auth/register` | No | — | Register a new user account |
| `POST` | `/auth/login` | No | 5 req/min (IP) | Authenticate and receive a JWT access token |
| `POST` | `/shorten` | Yes | 10 req/min (User) | Shorten a URL and generate a Base62 code |
| `GET` | `/{short_code}` | No | — | Redirect to the original URL and increment click count |
| `GET` | `/links/me` | Yes | — | Retrieve all shortened links created by the current user |
| `DELETE` | `/links/{id}` | Yes | — | Delete a link owned by the current user |

---

## Environment Variables

Create a `.env` file in the root directory based on `.env.example`:

```env
DATABASE_URL=postgresql+psycopg://<user>:<password>@<host>/<db>?sslmode=require
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your_random_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## Running Locally

### Option 1: Using Docker (Recommended)

```bash
# Build the image
docker build -t flashlink .

# Run the container with your local .env file
docker run -p 8000:8000 --env-file .env flashlink
```

### Option 2: Using `uv`

```bash
# Clone the repository
git clone https://github.com/subesh-cse/FlashLink.git
cd FlashLink

# Install dependencies
uv sync

# Run database migrations
uv run alembic upgrade head

# Start the development server
uv run uvicorn app.main:app --reload
```

Once running, open Swagger UI at `http://localhost:8000/docs`.

---

## Running Tests

```bash
uv run pytest
```