from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.db import Base, engine
from app.routers import auth, bookings, branches, dashboard, operations, payments, users, vehicles

settings = get_settings()
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Enterprise multi-role vehicle rental platform API",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in [auth.router, users.router, branches.router, vehicles.router, bookings.router, payments.router, operations.router, dashboard.router]:
    app.include_router(router, prefix="/api/v1")


@app.get("/")
def root():
    return {"name": settings.app_name, "status": "running", "docs": "/docs"}


@app.get("/health")
def health():
    return JSONResponse({"status": "healthy", "environment": settings.environment})
