from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import OvertakingEvent, Corridor, Train
from app.schemas.schemas import OvertakingEventResponse
from app.services.overtaking_engine import OvertakingEngine

router = APIRouter(prefix="/overtaking-events", tags=["Train Overtaking Analysis"])

@router.get("", response_model=List[OvertakingEventResponse])
def get_overtaking_events(
    corridor_id: Optional[int] = Query(None),
    verification_status: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    train_number: Optional[str] = Query(None),
    weekday: Optional[int] = Query(None), # 0=Mon, 6=Sun
    date_str: str = Query("2026-11-16"),
    db: Session = Depends(get_db)
):
    query = db.query(OvertakingEvent)
    if corridor_id:
        query = query.filter(OvertakingEvent.corridor_id == corridor_id)
    if verification_status:
        query = query.filter(OvertakingEvent.verification_status == verification_status)

    events = query.order_by(OvertakingEvent.scheduled_overtake_time).all()
    results = []

    for ev in events:
        t_overtaking = ev.overtaking_train
        t_overtaken = ev.overtaken_train
        corr = ev.corridor

        # Filter by category of overtaking train
        if category and t_overtaking and t_overtaking.train_category != category:
            continue

        # Filter by train number (either overtaking or overtaken)
        if train_number:
            if not (t_overtaking and train_number in t_overtaking.train_number) and \
               not (t_overtaken and train_number in t_overtaken.train_number):
                continue

        # Filter by weekday (check operating days mask)
        if weekday is not None and t_overtaking:
            # 0=Monday (index 0), 6=Sunday (index 6)
            if len(t_overtaking.operating_days) > weekday:
                if t_overtaking.operating_days[weekday] != '1':
                    continue

        if ev.station:
            loc = f"{ev.station.name} ({ev.station.code}) - Loop Line"
        elif ev.section_from and ev.section_to:
            loc = f"Section: {ev.section_from.code} – {ev.section_to.code}"
        else:
            loc = "Corridor Section"

        source_name = "COA / Yard Log" if ev.verification_status == "Verified" else "Working Timetable Precedence Engine"

        results.append({
            "id": ev.id,
            "corridor_id": ev.corridor_id,
            "overtaking_train_id": ev.overtaking_train_id,
            "overtaken_train_id": ev.overtaken_train_id,
            "station_id": ev.station_id,
            "section_from_station_id": ev.section_from_station_id,
            "section_to_station_id": ev.section_to_station_id,
            "event_date": ev.event_date,
            "scheduled_overtake_time": ev.scheduled_overtake_time,
            "actual_overtake_time": ev.actual_overtake_time,
            "direction": ev.direction,
            "scheduled_time_diff_min": ev.scheduled_time_diff_min,
            "overtaken_halt_minutes": ev.overtaken_halt_minutes,
            "verification_status": ev.verification_status,
            "confidence_score": ev.confidence_score,
            "data_source_id": ev.data_source_id,
            "notes": ev.notes,
            "overtaking_train_number": t_overtaking.train_number if t_overtaking else None,
            "overtaking_train_name": t_overtaking.train_name if t_overtaking else None,
            "overtaking_category": t_overtaking.train_category if t_overtaking else None,
            "overtaken_train_number": t_overtaken.train_number if t_overtaken else None,
            "overtaken_train_name": t_overtaken.train_name if t_overtaken else None,
            "overtaken_category": t_overtaken.train_category if t_overtaken else None,
            "location_name": loc,
            "corridor_name": corr.name if corr else None,
            "source_name": source_name
        })
    return results

@router.post("/run-engine")
def trigger_overtaking_analysis(
    corridor_id: int = Query(...),
    date_str: str = Query("2026-11-16"),
    db: Session = Depends(get_db)
):
    corr = db.query(Corridor).filter(Corridor.id == corridor_id).first()
    if not corr:
        raise HTTPException(status_code=404, detail="Corridor not found")

    events = OvertakingEngine.detect_overtakings_for_corridor(
        db=db,
        corridor_id=corridor_id,
        date_str=date_str,
        persist=True
    )

    return {
        "message": f"Overtaking analysis completed for {corr.name}.",
        "corridor_id": corridor_id,
        "events_detected_count": len(events),
        "events": events
    }
