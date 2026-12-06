"""
DeKUT Event Management System - FastAPI Application Entry Point.

Registers all API routers and configures middleware.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import Base, engine
from app.routers import (
    auth,
    events,
    interactions,
    locations,
    recommendations,
    rsvps,
    users,
    venues,
)

# Create all tables on startup (for dev; use Alembic in production)
# Import models so Base.metadata knows about them
import app.models  # noqa: F401

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="DeKUT Event Management System API",
    description="Backend API for the DeKUT Event Management Platform with Recommendation Engine",
    version="1.0.0",
)

settings = get_settings()

# Configure CORS with explicit trusted origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register Routers ──────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(events.router)
app.include_router(rsvps.router)
app.include_router(recommendations.router)
app.include_router(interactions.router)
app.include_router(venues.router)
app.include_router(locations.router)


# ── System Endpoints ──────────────────────────────────────────────────


@app.get("/health", tags=["System"])
def health_check():
    """
    Health check endpoint to verify backend operational status.
    """
    return {"status": "ok"}
