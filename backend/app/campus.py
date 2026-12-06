"""
Campus locations: loads backend/campus_locations.json and picks a sensible
venue for an event.

The JSON file is the single source of truth. Edit it, not this file, to add
or rename places.
"""

from __future__ import annotations

import json
import random
import re
from functools import lru_cache
from pathlib import Path

LOCATIONS_FILE = Path(__file__).resolve().parent.parent / "campus_locations.json"


def _label(name: str, code: str) -> str:
    """'Freedom Hall' + 'SOB' -> 'Freedom Hall (SOB)'; leave names that already carry the code."""
    if name.startswith(code) or f"({code}" in name:
        return name
    return f"{name} ({code})"


@lru_cache(maxsize=1)
def load_locations() -> list[dict]:
    """Return every location as a flat list of dicts: name, kind, building, bookable, confirmed, notes."""
    data = json.loads(LOCATIONS_FILE.read_text(encoding="utf-8"))
    out: list[dict] = []

    for b in data["buildings"]:
        code = b["code"]
        for v in b.get("venues", []):
            out.append(
                {
                    "name": _label(v["name"], code),
                    "kind": v["kind"],
                    "building": b["name"],
                    "building_code": code,
                    "bookable": v.get("bookable", True),
                    "confirmed": True,
                    "notes": v.get("notes", ""),
                }
            )
        for r in b.get("rooms", []):
            for n in range(r["start"], r["end"] + 1):
                out.append(
                    {
                        "name": f"{r['prefix']}{n}",
                        "kind": r["kind"],
                        "building": b["name"],
                        "building_code": code,
                        "bookable": True,
                        "confirmed": True,
                        "notes": "",
                    }
                )
        for o in b.get("offices", []):
            out.append(
                {
                    "name": _label(o["name"], code),
                    "kind": o.get("kind", "office"),
                    "building": b["name"],
                    "building_code": code,
                    "bookable": False,
                    "confirmed": not o.get("verify", False),
                    "notes": "",
                }
            )

    for o in data.get("outdoor", []):
        out.append(
            {
                "name": o["name"],
                "kind": o.get("kind", "outdoor"),
                "building": "Outdoors",
                "building_code": "",
                "bookable": True,
                "confirmed": o.get("confirmed", True),
                "notes": o.get("notes", ""),
            }
        )
    return out


def _by_kind(*kinds: str) -> list[str]:
    return [l["name"] for l in load_locations() if l["bookable"] and l["kind"] in kinds]


def _rooms(prefix: str) -> list[str]:
    """Numbered rooms, e.g. _rooms('RC') -> RC1..RC20."""
    pat = re.compile(rf"^{re.escape(prefix)}\d+$")
    return [l["name"] for l in load_locations() if l["bookable"] and pat.match(l["name"])]


def _named(*names: str) -> list[str]:
    wanted = {n.lower() for n in names}
    return [
        l["name"]
        for l in load_locations()
        if l["bookable"] and any(w in l["name"].lower() for w in wanted)
    ]


# ── Venue rules ───────────────────────────────────────────────────────
# Checked in order; first keyword match on the event title wins, then the
# category default is used. Each rule yields a pool of venue names.

_KEYWORD_RULES: list[tuple[re.Pattern, callable]] = [
    # open-air things
    (re.compile(r"bonfire|picnic|cleanup|stargazing|hiking|outdoor|sunset|photography walk|cycling"),
     lambda: _named("Open Grounds")),
    # food
    (re.compile(r"food|brunch|bake sale|cuisine|mixer|speed friending|karaoke"),
     lambda: _by_kind("dining") + _named("Freedom Hall")),
    # computers
    (re.compile(r"lan party|hackathon|ctf|buildathon|penetration|pen test|open source"),
     lambda: _named("Computer Lab", "IT Hub")),
    # GIS
    (re.compile(r"\bgis\b|remote sensing"),
     lambda: _named("GIS Lab")),
    # postgraduate / research
    (re.compile(r"thesis|grant writing|colloquium|reading group|journal club|peer review|research"),
     lambda: _named("Postgraduate Lab", "Sciences Library")),
    # exhibitions / literature
    (re.compile(r"exhibition|book club|literature|\bart\b|ceramics|studio"),
     lambda: _named("Cultural Library") + _rooms("RC")),
    # big shows
    (re.compile(r"gala night|music fest|fashion|concert|summit|expo|devfest|theatre|pitch competition|demo day|battle|slam|comedy"),
     lambda: _named("Freedom Hall", "Nellion Dome", "RC Auditorium")),
    # films
    (re.compile(r"film|movie|cinema|screening|documentary"),
     lambda: _named("RC Auditorium", "Nellion Dome")),
]

_CATEGORY_DEFAULTS: dict[str, callable] = {
    "Academic": lambda: _rooms("SOB Room ") + _rooms("RC") + _named("Sciences Library", "RC Auditorium"),
    "Social": lambda: _by_kind("dining") + _named("Freedom Hall", "Nellion Dome"),
    "Sports": lambda: _named("Sports Grounds"),
    "Workshop": lambda: _by_kind("computer_lab") + _named("IT Hub", "Postgraduate Lab"),
    "Cultural": lambda: _named("Freedom Hall", "Nellion Dome", "RC Auditorium", "Cultural Library"),
    "Tech": lambda: _by_kind("computer_lab") + _named("IT Hub", "RC Auditorium"),
    "Career": lambda: _named("Freedom Hall", "RC Auditorium", "Nellion Dome") + _rooms("SOB Room "),
}


def pick_location(title: str, category: str | None, rng: random.Random | None = None) -> str:
    """Choose a realistic venue for an event from its title and category."""
    rng = rng or random
    t = (title or "").lower()

    pool: list[str] = []
    for pattern, getter in _KEYWORD_RULES:
        if pattern.search(t):
            pool = getter()
            break
    if not pool:
        pool = _CATEGORY_DEFAULTS.get(category or "", lambda: _by_kind("hall", "classroom"))()
    if not pool:  # e.g. a venue was deleted from the JSON
        pool = _by_kind("hall", "classroom", "outdoor")
    return rng.choice(pool)


def bookable_location_names() -> list[str]:
    return [l["name"] for l in load_locations() if l["bookable"]]
