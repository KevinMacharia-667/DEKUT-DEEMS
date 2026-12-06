"""
Locations router: serves the campus venue list (from campus_locations.json)
so the frontend can offer a dropdown instead of free text.
"""

from fastapi import APIRouter, Query

from app.campus import load_locations

router = APIRouter(prefix="/locations", tags=["Locations"])


@router.get("", summary="List campus locations")
def list_locations(
    bookable_only: bool = Query(True, description="Hide offices / staff-only places"),
):
    locations = load_locations()
    if bookable_only:
        locations = [l for l in locations if l["bookable"]]
    return locations
