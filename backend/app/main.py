import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine, Base, SessionLocal
from app.services.seed_data import seed_database

# Existing Routers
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

# Upgraded & New Feature Routers
from app.api.zones import router as zones_router
from app.api.distances import router as distances_router
from app.api.platforms import router as platforms_router
from app.api.live_status import router as live_status_router
from app.api.admin import router as admin_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("railway_app")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables and seed master data
    logger.info("Initializing Indian Railways database schema...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    
    yield
    logger.info("Railway traffic service shutting down.")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description="Enterprise Decision-Support, Comprehensive Database and Simulation Platform for Indian Railways Traffic Analysis",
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

# Register API v1 routers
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

# New modules
app.include_router(zones_router, prefix=settings.API_V1_STR)
app.include_router(distances_router, prefix=settings.API_V1_STR)
app.include_router(platforms_router, prefix=settings.API_V1_STR)
app.include_router(live_status_router, prefix=settings.API_V1_STR)
app.include_router(admin_router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "system": settings.PROJECT_NAME,
        "version": settings.PROJECT_VERSION,
        "status": "OPERATIONAL",
        "dataset_version": "IR-MASTER-2026.11",
        "docs_url": "/docs",
        "disclaimer": "Decision-support and simulation system only. Does not issue movement authorities or operate signalling and interlocking equipment."
    }

@app.get("/health")
def health_check():
    return {"status": "HEALTHY", "code": 200}
