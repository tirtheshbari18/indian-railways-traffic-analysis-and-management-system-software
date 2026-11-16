from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import Train, TrainStop, Station, Corridor, TrainRoute
from app.schemas.schemas import TrainCreate, TrainResponse, TrainStopCreate, TrainStopResponse

router = APIRouter(prefix="/trains", tags=["Trains"])

@router.get("", response_model=List[TrainResponse])
def get_trains(
    category: Optional[str] = Query(None),
    corridor_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Train)
    if category:
        query = query.filter(Train.train_category == category)
    if search:
        query = query.filter(
            (Train.train_number.ilike(f"%{search}%")) |
            (Train.train_name.ilike(f"%{search}%"))
        )

    trains = query.order_by(Train.priority, Train.train_number).all()
    results = []
    for t in trains:
        orig = t.origin_station
        dest = t.destination_station
        stops_res = []
        for s in t.stops:
            stn = s.station
            stops_res.append({
                "id": s.id,
                "train_id": s.train_id,
                "station_id": s.station_id,
                "sequence_number": s.sequence_number,
                "arrival_time": s.arrival_time,
                "departure_time": s.departure_time,
                "halt_duration_minutes": s.halt_duration_minutes,
                "distance_km": s.distance_km,
                "day_count": s.day_count,
                "platform_number": s.platform_number,
                "is_through_pass": s.is_through_pass,
                "station_code": stn.code if stn else None,
                "station_name": stn.name if stn else None
            })

        results.append({
            "id": t.id,
            "train_number": t.train_number,
            "train_name": t.train_name,
            "train_category": t.train_category,
            "origin_station_id": t.origin_station_id,
            "destination_station_id": t.destination_station_id,
            "operating_days": t.operating_days,
            "scheduled_speed_kmh": t.scheduled_speed_kmh,
            "max_speed_kmh": t.max_speed_kmh,
            "rake_type": t.rake_type,
            "total_distance_km": t.total_distance_km,
            "return_train_number": t.return_train_number,
            "priority": t.priority,
            "created_at": t.created_at,
            "origin_code": orig.code if orig else None,
            "origin_name": orig.name if orig else None,
            "destination_code": dest.code if dest else None,
            "destination_name": dest.name if dest else None,
            "stops": stops_res
        })
    return results

@router.get("/{train_id}", response_model=TrainResponse)
def get_train(train_id: int, db: Session = Depends(get_db)):
    t = db.query(Train).filter(Train.id == train_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Train not found")

    orig = t.origin_station
    dest = t.destination_station
    stops_res = []
    for s in t.stops:
        stn = s.station
        stops_res.append({
            "id": s.id,
            "train_id": s.train_id,
            "station_id": s.station_id,
            "sequence_number": s.sequence_number,
            "arrival_time": s.arrival_time,
            "departure_time": s.departure_time,
            "halt_duration_minutes": s.halt_duration_minutes,
            "distance_km": s.distance_km,
            "day_count": s.day_count,
            "platform_number": s.platform_number,
            "is_through_pass": s.is_through_pass,
            "station_code": stn.code if stn else None,
            "station_name": stn.name if stn else None
        })

    return {
        "id": t.id,
        "train_number": t.train_number,
        "train_name": t.train_name,
        "train_category": t.train_category,
        "origin_station_id": t.origin_station_id,
        "destination_station_id": t.destination_station_id,
        "operating_days": t.operating_days,
        "scheduled_speed_kmh": t.scheduled_speed_kmh,
        "max_speed_kmh": t.max_speed_kmh,
        "rake_type": t.rake_type,
        "total_distance_km": t.total_distance_km,
        "return_train_number": t.return_train_number,
        "priority": t.priority,
        "created_at": t.created_at,
        "origin_code": orig.code if orig else None,
        "origin_name": orig.name if orig else None,
        "destination_code": dest.code if dest else None,
        "destination_name": dest.name if dest else None,
        "stops": stops_res
    }

@router.post("", response_model=TrainResponse)
def create_train(payload: TrainCreate, db: Session = Depends(get_db)):
    # Prevent duplicate train records
    existing = db.query(Train).filter(Train.train_number == payload.train_number.strip()).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Duplicate train error: Train number '{payload.train_number}' already registered in Master Database"
        )

    orig = db.query(Station).filter(Station.id == payload.origin_station_id).first()
    dest = db.query(Station).filter(Station.id == payload.destination_station_id).first()
    if not orig or not dest:
        raise HTTPException(status_code=400, detail="Invalid origin or destination station")

    train_obj = Train(
        train_number=payload.train_number.strip(),
        train_name=payload.train_name.strip(),
        train_category=payload.train_category,
        origin_station_id=payload.origin_station_id,
        destination_station_id=payload.destination_station_id,
        operating_days=payload.operating_days,
        scheduled_speed_kmh=payload.scheduled_speed_kmh,
        max_speed_kmh=payload.max_speed_kmh,
        rake_type=payload.rake_type,
        total_distance_km=payload.total_distance_km,
        return_train_number=payload.return_train_number,
        priority=payload.priority
    )
    db.add(train_obj)
    db.commit()
    db.refresh(train_obj)

    # Add stops if provided
    if payload.stops:
        for st in payload.stops:
            stop_obj = TrainStop(
                train_id=train_obj.id,
                station_id=st.station_id,
                sequence_number=st.sequence_number,
                arrival_time=st.arrival_time,
                departure_time=st.departure_time,
                halt_duration_minutes=st.halt_duration_minutes,
                distance_km=st.distance_km,
                day_count=st.day_count,
                platform_number=st.platform_number,
                is_through_pass=st.is_through_pass
            )
            db.add(stop_obj)
        db.commit()

    return get_train(train_obj.id, db)
