from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import CrossingEvent, Corridor
from app.schemas.schemas import CrossingEventResponse
from app.services.crossing_engine import CrossingEngine

router = APIRouter(prefix="/crossing-events", tags=["Train Crossing Analysis"])

@router.get("", response_model=List[CrossingEventResponse])
def get_crossing_events(
    corridor_id: Optional[int] = Query(None),
    verification_status: Optional[str] = Query(None),
    train_number: Optional[str] = Query(None),
    date_str: str = Query("2026-11-16"),
    db: Session = Depends(get_db)
):
    query = db.query(CrossingEvent)
    if corridor_id:
        query = query.filter(CrossingEvent.corridor_id == corridor_id)
    if verification_status:
        query = query.filter(CrossingEvent.verification_status == verification_status)

    events = query.order_by(CrossingEvent.scheduled_crossing_time).all()
    results = []

    for ev in events:
        t1 = ev.train1
        t2 = ev.train2
        corr = ev.corridor

        # Filter by train_number if requested
        if train_number:
            if not (t1 and train_number in t1.train_number) and not (t2 and train_number in t2.train_number):
                continue

        # Determine readable location name
        if ev.station:
            loc = f"{ev.station.name} ({ev.station.code}) - Station"
        elif ev.section_from and ev.section_to:
            loc = f"Section: {ev.section_from.code} – {ev.section_to.code}"
        else:
            loc = "Corridor Block Section"

        source_name = "COA / NTES Movement Log" if ev.verification_status == "Verified" else "Calculated Trajectory Intersection"

        results.append({
            "id": ev.id,
            "corridor_id": ev.corridor_id,
            "train1_id": ev.train1_id,
            "train2_id": ev.train2_id,
            "station_id": ev.station_id,
            "section_from_station_id": ev.section_from_station_id,
            "section_to_station_id": ev.section_to_station_id,
            "event_date": ev.event_date,
            "scheduled_crossing_time": ev.scheduled_crossing_time,
            "actual_crossing_time": ev.actual_crossing_time,
            "train1_direction": ev.train1_direction,
            "train2_direction": ev.train2_direction,
            "train1_scheduled_arr": ev.train1_scheduled_arr,
            "train1_scheduled_dep": ev.train1_scheduled_dep,
            "train2_scheduled_arr": ev.train2_scheduled_arr,
            "train2_scheduled_dep": ev.train2_scheduled_dep,
            "verification_status": ev.verification_status,
            "confidence_score": ev.confidence_score,
            "data_source_id": ev.data_source_id,
            "notes": ev.notes,
            "train1_number": t1.train_number if t1 else None,
            "train1_name": t1.train_name if t1 else None,
            "train1_category": t1.train_category if t1 else None,
            "train2_number": t2.train_number if t2 else None,
            "train2_name": t2.train_name if t2 else None,
            "train2_category": t2.train_category if t2 else None,
            "location_name": loc,
            "corridor_name": corr.name if corr else None,
            "source_name": source_name
        })
    return results

@router.post("/run-engine")
def trigger_crossing_analysis(
    corridor_id: int = Query(...),
    date_str: str = Query("2026-11-16"),
    db: Session = Depends(get_db)
):
    corr = db.query(Corridor).filter(Corridor.id == corridor_id).first()
    if not corr:
        raise HTTPException(status_code=404, detail="Corridor not found")

    events = CrossingEngine.detect_crossings_for_corridor(
        db=db,
        corridor_id=corridor_id,
        date_str=date_str,
        persist=True
    )

    return {
        "message": f"Crossing analysis completed for {corr.name}.",
        "corridor_id": corridor_id,
        "events_detected_count": len(events),
        "events": events
    }
