from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, text
from sqlalchemy.orm import Session, selectinload

from app.config import settings
from app.database import get_db, init_db
from app.models import Project
from app.routes.projects import router as projects_router
from app.routes.tasks import router as tasks_router
from app.schemas import ProjectStatus

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

app.include_router(projects_router)
app.include_router(tasks_router)


@app.get("/", response_class=HTMLResponse)
def home_page(
    request: Request,
    project_status: ProjectStatus | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Project)
        .options(selectinload(Project.tasks))
        .order_by(Project.id.asc())
    )
    if project_status is not None:
        stmt = stmt.where(Project.status == project_status)

    projects = list(db.scalars(stmt).all())
    total_tasks = sum(len(p.tasks) for p in projects)
    completed_tasks = sum(1 for p in projects for t in p.tasks if t.is_completed)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "app_name": settings.app_name,
            "projects": projects,
            "selected_status": project_status,
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
        },
    )


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "service": "project-manager-api",
            "database": "connected",
        }
    except Exception:
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "service": "project-manager-api",
                "database": "disconnected",
            },
        )
