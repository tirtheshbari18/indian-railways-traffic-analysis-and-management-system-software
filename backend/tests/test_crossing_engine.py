from app.services.crossing_engine import CrossingEngine, time_to_minutes, minutes_to_time
from app.models.database_models import Corridor

def test_time_conversions():
    assert time_to_minutes("06:00") == 360
    assert time_to_minutes("12:30") == 750
    assert time_to_minutes("23:59") == 1439
    assert time_to_minutes(None) is None
    assert minutes_to_time(360) == "06:00"
    assert minutes_to_time(750) == "12:30"

def test_crossing_detection(db):
    corridor = db.query(Corridor).filter(Corridor.code == "MMCT-ADI").first()
    assert corridor is not None

    events = CrossingEngine.detect_crossings_for_corridor(
        db=db,
        corridor_id=corridor.id,
        date_str="2026-11-16",
        persist=False
    )

    assert len(events) > 0
    # Every crossing event must involve opposite directions
    for ev in events:
        assert ev["train1_direction"] == "DOWN"
        assert ev["train2_direction"] == "UP"
        assert ev["train1_number"] != ev["train2_number"]
        assert ev["scheduled_crossing_time"] is not None
        assert ev["confidence_score"] >= 0.8
        assert ev["verification_status"] in ["Verified", "Predicted", "Simulated"]
