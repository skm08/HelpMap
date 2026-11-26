# HelpMap BD

HelpMap BD is an anonymous, community-powered platform for sharing help requests and finding nearby ways to help across Bangladesh. Public visitors can browse, post, comment, offer help, and report content without an account. Django Admin is the only sign-in area.

HelpMap does not guarantee that help will be available and is not an emergency service. If someone is in immediate danger, contact Bangladesh's official emergency service at **999**.

## Quick start with Docker (recommended)

### Requirements

- Docker Desktop with Docker Compose v2, or Docker Engine and the Compose plugin
- Internet access for downloading container images, JavaScript/Python packages, and map tiles

### Start the application

From the repository root, copy the example environment file:

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**macOS/Linux**

```sh
cp .env.example .env
```

The example values are for local development. Then build and start the services:

```sh
docker compose up --build -d
```

Compose starts MySQL and Redis, waits for their health checks, applies Django migrations, loads the 64 district records and default categories, and serves the React app.

| Service | Address |
| --- | --- |
| Public website | [http://localhost:8080](http://localhost:8080) |
| Django API | [http://localhost:8000/api/v1/](http://localhost:8000/api/v1/) |
| API documentation | [http://localhost:8000/api/docs/](http://localhost:8000/api/docs/) |
| Django Admin | [http://localhost:8000/admin/](http://localhost:8000/admin/) |

Create an administrator when you need to review or moderate content:

```sh
docker compose exec backend python manage.py createsuperuser
```

There are no public user accounts. The seed command creates districts and categories only; it does not add fictitious help requests.

### Useful Docker commands

```sh
# Follow application logs
docker compose logs -f backend frontend

# Check service status
docker compose ps

# Stop the services and keep the database
docker compose down

# Run backend tests in an isolated SQLite test database
docker compose exec -e DB_ENGINE=sqlite backend pytest -q

# Rebuild after changing frontend or backend dependencies
docker compose up --build -d
```

The MySQL database and Redis cache persist in named Docker volumes. To erase the local database and cache as well as stop the services, run `docker compose down -v`. **This permanently deletes the local database contents.**

## Run without Docker

You can run Django with SQLite for local development, and run Vite separately. MySQL and Redis are not needed in this setup.

### Requirements

- Python 3.12 or newer
- Node.js 20 or newer and npm
- Git (if cloning the repository)

### 1. Install and start Django

Create a virtual environment from the repository root.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
```

**macOS/Linux**

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
```

Set SQLite mode, migrate, and load the district/category records:

**Windows PowerShell**

```powershell
$env:DB_ENGINE = "sqlite"
Set-Location backend
python manage.py migrate
python manage.py seed_helpmap
python manage.py runserver 0.0.0.0:8000
```

**macOS/Linux**

```sh
cd backend
DB_ENGINE=sqlite python manage.py migrate
DB_ENGINE=sqlite python manage.py seed_helpmap
DB_ENGINE=sqlite python manage.py runserver 0.0.0.0:8000
```

Keep this terminal running. SQLite data is stored in `backend/db.sqlite3`.

### 2. Install and start React

In a second terminal, from the repository root:

```sh
cd frontend
npm ci
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). Vite proxies API and Admin requests to `http://localhost:8000` by default. To use another backend address, set `VITE_API_TARGET` before starting Vite.

### Use a local MySQL database instead

Start MySQL 8 and Redis 7 yourself, create a MySQL database and user, then set `DB_ENGINE=mysql`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_HOST`, `MYSQL_PORT`, and `REDIS_URL` in the backend environment. Install the `mysqlclient` driver in addition to the common dependencies with `python -m pip install mysqlclient`. Run the migration and seed commands above from `backend/` after setting those variables.

## Configuration

Docker Compose reads values from `.env`; see [.env.example](.env.example). Common settings include database credentials, Django's secret key and debug mode, allowed hosts, CORS and CSRF origins, Redis URL, request rate limits, and map tile URL/attribution.

The district polygons are bundled locally, so the boundaries do not rely on a runtime boundary download. The background map tiles use OpenStreetMap by default and need an internet connection. If you select a different tile service, configure its URL and provide the attribution required by that provider.

## Tests and build checks

With Docker running:

```sh
docker compose exec -e DB_ENGINE=sqlite backend pytest -q
docker compose exec backend python manage.py check
docker compose exec backend python manage.py spectacular --validate --file /tmp/schema.yml
```

Frontend production build and dependency audit:

```sh
cd frontend
npm ci
npm run build
npm audit
```

## Production deployment

The optional Caddy configuration terminates HTTPS and obtains certificates for a real domain. Before using it, edit `.env` with a strong, unique `DJANGO_SECRET_KEY`, unique MySQL passwords, `DJANGO_DEBUG=0`, the real `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`, and `HELPMAP_DOMAIN`. Point the domain's DNS to the server, then run:

```sh
docker compose -f docker-compose.yml -f docker-compose.prod.yml up --build -d
```

The production Compose overlay was configuration-checked, but has not been deployed against a public domain. Add backups, monitoring, restricted admin access, and a CAPTCHA or equivalent abuse challenge before accepting unrestricted public traffic.

## Current scope and limitations

- Anonymous request, comment, offer, referral-link, and report flows are available through the public site and API.
- Private request management uses a one-time capability. The raw token is shown once; keep its private link safe.
- Public request responses do not include precise coordinates, private contact data, or management-token hashes. Map pins use stable approximate district positions.
- The bundled district boundary data comes from geoBoundaries Bangladesh ADM2; source and attribution information are in [`data/bangladesh/README.md`](data/bangladesh/README.md).
- Full Bangla translation, CAPTCHA, marker clustering, authoritative Bengali district/division metadata, richer admin dashboards, and browser end-to-end tests remain future work.

## Repository layout

```text
backend/                 Django project, API, models, migrations, and tests
frontend/                React, TypeScript, Vite, and Leaflet application
data/bangladesh/         Bundled district boundary source data
docker/                  Caddy reverse-proxy configuration
docs/                    Implementation checklist and project notes
docker-compose.yml        Local MySQL, Redis, backend, and frontend services
docker-compose.prod.yml   Optional HTTPS production overlay
```
