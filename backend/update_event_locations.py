"""
Re-assign locations on the events ALREADY in dekut_events.db using
campus_locations.json, without touching event IDs, RSVPs or ground truth.

Run from the backend directory:
    python update_event_locations.py          # apply
    python update_event_locations.py --dry    # preview only
"""

import random
import sys

from app.campus import pick_location
from app.database import SessionLocal
from app.models.event import Event


def main(dry: bool = False) -> None:
    rng = random.Random(42)  # fixed seed -> same result every run
    db = SessionLocal()
    try:
        events = db.query(Event).order_by(Event.title).all()
        for e in events:
            new = pick_location(e.title, e.category, rng)
            if dry:
                print(f"{e.title[:40]:40} {e.location!s:22} -> {new}")
            else:
                e.location = new
        if not dry:
            db.commit()
        print(f"{'Previewed' if dry else 'Updated'} {len(events)} events.")
    finally:
        db.close()


if __name__ == "__main__":
    main(dry="--dry" in sys.argv)
