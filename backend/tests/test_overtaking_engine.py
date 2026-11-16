from app.services.overtaking_engine import OvertakingEngine
from app.models.database_models import Corridor

def test_overtaking_detection(db):
    corridor = db.query(Corridor).filter(Corridor.code == "MMCT-ADI").first()
    assert corridor is not None

    events = OvertakingEngine.detect_overtakings_for_corridor(
        db=db,
        corridor_id=corridor.id,
        date_str="2026-11-16",
        persist=False
    )

    assert len(events) > 0
    for ev in events:
        assert ev["overtaking_train_number"] != ev["overtaken_train_number"]
        assert ev["direction"] in ["DOWN", "UP"]
        assert ev["scheduled_overtake_time"] is not None
        assert ev["verification_status"] in ["Verified", "Predicted", "Simulated"]
