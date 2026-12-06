"""
Tests for the DeKUT campus venues API (/venues).
"""


def test_get_venues_all(client):
    response = client.get("/venues")
    assert response.status_code == 200
    venues = response.json()
    assert isinstance(venues, list)
    assert len(venues) > 0

    sample = venues[0]
    for key in ("name", "area", "kind", "categories", "source", "note"):
        assert key in sample


def test_get_venues_filter_sports(client):
    response = client.get("/venues?category=Sports")
    assert response.status_code == 200
    venues = response.json()
    assert isinstance(venues, list)
    assert len(venues) > 0

    # All returned venues must explicitly support Sports
    for v in venues:
        assert "Sports" in v["categories"]

    # Sports must not return libraries or labs
    kinds = {v["kind"] for v in venues}
    assert "library" not in kinds, "Sports venues must not return libraries"
    assert "lab" not in kinds, "Sports venues must not return laboratories"

    # Verify expected sports facilities exist
    venue_names = [v["name"] for v in venues]
    assert any("Pitch" in name or "Court" in name or "Grounds" in name for name in venue_names)


def test_get_venues_filter_academic(client):
    response = client.get("/venues?category=Academic")
    assert response.status_code == 200
    venues = response.json()
    assert len(venues) > 0

    for v in venues:
        assert "Academic" in v["categories"]

    venue_names = [v["name"] for v in venues]
    assert any("Library" in name or "Resource Centre" in name or "Block" in name for name in venue_names)
    assert not any("Rugby Pitch" in name for name in venue_names)


def test_get_venues_filter_unknown_category_fallback(client):
    """Unknown category falls back gracefully to all venues so the picker is never empty."""
    response = client.get("/venues?category=NonExistentCategoryXYZ")
    assert response.status_code == 200
    venues = response.json()
    assert isinstance(venues, list)
    assert len(venues) > 0


def test_venues_source_metadata(client):
    response = client.get("/venues")
    assert response.status_code == 200
    venues = response.json()
    valid_sources = {"official", "secondary", "unverified"}

    for v in venues:
        assert v["source"] in valid_sources, f"Invalid source {v['source']} for {v['name']}"
        assert v["name"].strip() != ""
        assert v["area"].strip() != ""


def test_venues_include_campus_locations_json(client):
    """Real campus locations from campus_locations.json appear in /venues and /locations."""
    venues_resp = client.get("/venues")
    assert venues_resp.status_code == 200
    venue_names = {v["name"] for v in venues_resp.json()}
    for expected in (
        "Freedom Hall (SOB)",
        "Nellion Dome (RC)",
        "RC Computer Lab 1 (RCCL1)",
        "Sciences Library (RC)",
        "RC1",
        "SOB Room 1",
    ):
        assert expected in venue_names
    assert "Lecturers' Mess (SOE)" not in venue_names

    loc_resp = client.get("/locations")
    assert loc_resp.status_code == 200
    bookable_names = {l["name"] for l in loc_resp.json()}
    assert "Freedom Hall (SOB)" in bookable_names
    assert "Lecturers' Mess (SOE)" not in bookable_names

    all_loc_resp = client.get("/locations?bookable_only=false")
    assert all_loc_resp.status_code == 200
    all_names = {l["name"] for l in all_loc_resp.json()}
    assert "Lecturers' Mess (SOE)" in all_names
