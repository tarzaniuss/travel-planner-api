# Travel Planner API

A REST API for planning cultural trips using artworks from the [Art Institute of Chicago](https://www.artic.edu/) public collection.

Users create travel projects, add artworks as places to visit, attach notes, and mark places as visited. When all places are visited, the project is automatically marked as completed.

## Tech Stack

- **Python 3.11**
- **FastAPI** — web framework with automatic OpenAPI/Swagger docs
- **SQLAlchemy 2** — ORM with SQLite
- **Pydantic v2** — request/response validation
- **httpx** — HTTP client for AIC API integration

---

## Getting Started

### Option 1: Local (without Docker)

**1. Clone and enter the project**
```bash
cd "Travel Planner"
```

**2. Create virtual environment and install dependencies**
```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**3. Configure environment**
```bash
cp .env.example .env
```
Edit `.env` to change credentials if needed. Default: `admin` / `secret`.

**4. Run the server**
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

---

### Option 2: Docker

**1. Build and run**
```bash
docker compose up --build
```

**2. To change credentials**, edit the `environment` section in `docker-compose.yml`.

The API will be available at `http://localhost:8000`

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./travel_planner.db` | Database connection string |
| `AIC_BASE_URL` | `https://api.artic.edu/api/v1` | Art Institute of Chicago API base URL |
| `API_USERNAME` | `admin` | Basic Auth username |
| `API_PASSWORD` | `secret` | Basic Auth password |
| `DEBUG` | `false` | Enable SQLAlchemy query logging |

---

## API Documentation

Once the server is running:

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

All endpoints require **HTTP Basic Authentication**. In Swagger UI, click the **Authorize** button and enter your credentials.

---

## Endpoints Overview

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Public health check |
| POST | `/api/v1/projects` | Create a project (optionally with places) |
| GET | `/api/v1/projects` | List projects (paginated, filterable) |
| GET | `/api/v1/projects/{id}` | Get project with all places |
| PATCH | `/api/v1/projects/{id}` | Update project name/description/date |
| DELETE | `/api/v1/projects/{id}` | Delete project (blocked if any places visited) |
| POST | `/api/v1/projects/{id}/places` | Add a place to a project |
| GET | `/api/v1/projects/{id}/places` | List all places in a project |
| GET | `/api/v1/projects/{id}/places/{pid}` | Get a single place |
| PATCH | `/api/v1/projects/{id}/places/{pid}` | Update notes or mark as visited |

---

## Example Requests

### Create a project with places

```bash
curl -u admin:secret -X POST http://localhost:8000/api/v1/projects \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Chicago Art Tour",
    "description": "Spring visit to AIC",
    "start_date": "2026-05-10",
    "place_external_ids": [27992, 111628, 20684]
  }'
```

### Add a place to an existing project

```bash
curl -u admin:secret -X POST http://localhost:8000/api/v1/projects/1/places \
  -H "Content-Type: application/json" \
  -d '{"external_id": 27992, "notes": "Meet here at 10am"}'
```

### Mark a place as visited

```bash
curl -u admin:secret -X PATCH http://localhost:8000/api/v1/projects/1/places/1 \
  -H "Content-Type: application/json" \
  -d '{"is_visited": true}'
```

### List projects filtered by status

```bash
curl -u admin:secret "http://localhost:8000/api/v1/projects?status=ACTIVE&page=1&page_size=10"
```

---

## AIC Artwork IDs for Testing

| ID | Title | Artist |
|---|---|---|
| `27992` | A Sunday on La Grande Jatte — 1884 | Georges Seurat |
| `111628` | Nighthawks | Edward Hopper |
| `20684` | Paris Street; Rainy Day | Gustave Caillebotte |
| `16487` | The Bay of Marseille, Seen from L'Estaque | Paul Cézanne |
| `14586` | The Poet's Garden | Vincent van Gogh |

---

## Business Rules

- A project can have **1–10 places**
- The same artwork **cannot be added twice** to the same project
- A project **cannot be deleted** if any of its places are marked as visited
- When **all places** in a project are visited, the project status automatically changes to `COMPLETED`
- Each place is validated against the **AIC public API** before being stored
