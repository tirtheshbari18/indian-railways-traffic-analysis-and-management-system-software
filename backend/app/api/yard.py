from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import StationYardEvent, Station, Train
from app.schemas.schemas import StationYardEventCreate, StationYardEventResponse

router = APIRouter(prefix="/yard-events", tags=["Station Yard Traffic"])

YARD_CATEGORIES = [
    "Platform traffic",
    "Loop line traffic",
    "Yard traffic",
    "Siding traffic",
    "Through traffic",
    "Arrival traffic",
    "Departure traffic",
    "Shunting records"
]

@router.get("/categories")
def get_yard_categories():
    return {"categories": YARD_CATEGORIES}

@router.get("", response_model=List[StationYardEventResponse])
def get_yard_events(
    station_id: Optional[int] = Query(None),
    event_category: Optional[str] = Query(None),
    track_number: Optional[str] = Query(None),
    date_str: str = Query("2026-11-16"),
    db: Session = Depends(get_db)
):
    query = db.query(StationYardEvent)
    if station_id:
        query = query.filter(StationYardEvent.station_id == station_id)
    if event_category:
        query = query.filter(StationYardEvent.event_category == event_category)
    if track_number:
        query = query.filter(StationYardEvent.track_number == track_number)

    events = query.order_by(StationYardEvent.entry_time).all()
    results = []

    for ev in events:
        stn = ev.station
        trn = ev.train
        results.append({
            "id": ev.id,
            "station_id": ev.station_id,
            "train_id": ev.train_id,
            "event_category": ev.event_category,
            "track_number": ev.track_number,
            "entry_time": ev.entry_time,
            "exit_time": ev.exit_time,
            "duration_minutes": ev.duration_minutes,
            "event_date": ev.event_date,
            "shunting_details": ev.shunting_details,
            "status": ev.status,
            "verification_status": ev.verification_status,
            "data_source_id": ev.data_source_id,
            "station_code": stn.code if stn else None,
            "station_name": stn.name if stn else None,
            "train_number": trn.train_number if trn else None,
            "train_name": trn.train_name if trn else None
        })
    return results

@router.post("", response_model=StationYardEventResponse)
def create_yard_event(payload: StationYardEventCreate, db: Session = Depends(get_db)):
    stn = db.query(Station).filter(Station.id == payload.station_id).first()
    if not stn:
        raise HTTPException(status_code=404, detail="Station not found")

    if payload.train_id:
        trn = db.query(Train).filter(Train.id == payload.train_id).first()
        if not trn:
            raise HTTPException(status_code=404, detail="Train not found")

    new_ev = StationYardEvent(
        station_id=payload.station_id,
        train_id=payload.train_id,
        event_category=payload.event_category,
        track_number=payload.track_number,
        entry_time=payload.entry_time,
        exit_time=payload.exit_time,
        duration_minutes=payload.duration_minutes,
        event_date=payload.event_date,
        shunting_details=payload.shunting_details,
        status=payload.status,
        verification_status=payload.verification_status,
        data_source_id=payload.data_source_id
    )
    db.add(new_ev)
    db.commit()
    db.refresh(new_ev)

    trn = new_ev.train
    return {
        "id": new_ev.id,
        "station_id": new_ev.station_id,
        "train_id": new_ev.train_id,
        "event_category": new_ev.event_category,
        "track_number": new_ev.track_number,
        "entry_time": new_ev.entry_time,
        "exit_time": new_ev.exit_time,
        "duration_minutes": new_ev.duration_minutes,
        "event_date": new_ev.event_date,
        "shunting_details": new_ev.shunting_details,
        "status": new_ev.status,
        "verification_status": new_ev.verification_status,
        "data_source_id": new_ev.data_source_id,
        "station_code": stn.code,
        "station_name": stn.name,
        "train_number": trn.train_number if trn else None,
        "train_name": trn.train_name if trn else None
    }
