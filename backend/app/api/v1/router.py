# router.py
"""Aggregates all v1 routers under /api/v1."""

from fastapi import APIRouter

from app.api.v1 import analyze, ingest, investigations

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(analyze.router)
api_router.include_router(ingest.router)
api_router.include_router(investigations.router)
