import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine, Base, SessionLocal
from app.services.seed_data import seed_database

# Routers
from app.api.dashboard import router as dashboard_router
from app.api.corridors import router as corridors_router
from app.api.stations import router as stations_router
from app.api.trains import router as trains_router
from app.api.crossing import router as crossing_router
from app.api.overtaking import router as overtaking_router
from app.api.yard import router as yard_router
from app.api.intermediate import router as intermediate_router
from app.api.timeline import router as timeline_router
from app.api.map import router as map_router
from app.api.analysis import router as analysis_router
from app.api.reports import router as reports_router
from app.api.imports import router as imports_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("railway_app")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables and seed master data
    logger.info("Initializing database schema...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    
    yield
    # Shutdown logic if any
    logger.info("Railway traffic service shutting down.")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description="Enterprise Decision-Support and Simulation Platform for Indian Railways Traffic Analysis",
    lifespan=lifespan
)

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routers registration
app.include_router(dashboard_router, prefix=settings.API_V1_STR)
app.include_router(corridors_router, prefix=settings.API_V1_STR)
app.include_router(stations_router, prefix=settings.API_V1_STR)
app.include_router(trains_router, prefix=settings.API_V1_STR)
app.include_router(crossing_router, prefix=settings.API_V1_STR)
app.include_router(overtaking_router, prefix=settings.API_V1_STR)
app.include_router(yard_router, prefix=settings.API_V1_STR)
app.include_router(intermediate_router, prefix=settings.API_V1_STR)
app.include_router(timeline_router, prefix=settings.API_V1_STR)
app.include_router(map_router, prefix=settings.API_V1_STR)
app.include_router(analysis_router, prefix=settings.API_V1_STR)
app.include_router(reports_router, prefix=settings.API_V1_STR)
app.include_router(imports_router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "system": settings.PROJECT_NAME,
        "version": settings.PROJECT_VERSION,
        "status": "OPERATIONAL",
        "docs_url": "/docs",
        "disclaimer": "Decision-support and simulation system only. Does not issue movement authorities or operate interlocking."
    }

@app.get("/health")
def health_check():
    return {"status": "HEALTHY", "code": 200}
