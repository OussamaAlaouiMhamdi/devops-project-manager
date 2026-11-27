# Plateforme Web de Gestion des Projets avec CI/CD

A containerized full-stack project and task management web application built with **FastAPI**, **PostgreSQL**, **SQLAlchemy 2.0**, **Jinja2**, **Docker Compose**, and **GitHub Actions**.

## Architecture

    [Developer Push / PR to main]
                  |
                  v
       +---------------------+
       |   GitHub Actions    |  --> Runs pytest suite & builds Docker image
       +---------------------+
                  |
                  v
       +----------------------------------------------------+
       |             Docker Compose Environment             |
       |                                                    |
       |  +----------------------+    +------------------+  |
       |  |  FastAPI Web & API   |--->|  PostgreSQL 16   |  |
       |  |  (Uvicorn + Jinja2)  |    | (pgdata volume)  |  |
       |  +----------+-----------+    +------------------+  |
       |             | exposes /, /health, /docs, /api/*    |
       +-------------+--------------------------------------+
                     |
                     v
            [Browser / Live Demo]

## Technology Stack

- **Backend & Web UI:** Python 3.13, FastAPI, Uvicorn, Jinja2, HTML/CSS
- **Database & ORM:** PostgreSQL 16 (Alpine), SQLAlchemy 2.0, Psycopg 3, Pydantic Settings
- **Containerization & Orchestration:** Docker, Docker Compose
- **Automated Testing & CI/CD:** Pytest, GitHub Actions

## Quick Start (Docker Compose)

1. Copy the environment template and set a strong database password in `.env`:

       cp .env.example .env

2. Build and start the multi-container stack:

       docker compose up -d --build

3. Verify container health and endpoints:
   - **Web Interface:** http://localhost:8000/
   - **Interactive API Docs (Swagger UI):** http://localhost:8000/docs
   - **Health Check:** http://localhost:8000/health

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Web dashboard for managing projects and tasks |
| `GET` | `/health` | Application and PostgreSQL connectivity health check |
| `POST` | `/api/projects` | Create a new project (`201 Created`) |
| `GET` | `/api/projects` | List projects (optional `?status=planned\|in_progress\|done`) |
| `GET` | `/api/projects/{id}` | Retrieve a single project and its tasks |
| `PATCH` | `/api/projects/{id}` | Partially update project fields |
| `DELETE` | `/api/projects/{id}` | Delete a project and cascade-delete its tasks |
| `POST` | `/api/projects/{id}/tasks` | Create a task inside a project |
| `GET` | `/api/projects/{id}/tasks` | List tasks belonging to a project |
| `PATCH` | `/api/tasks/{id}` | Update a task's title or completion status |
| `DELETE` | `/api/tasks/{id}` | Delete a task |

## Running Automated Tests

    source .venv/bin/activate
    pytest -v
