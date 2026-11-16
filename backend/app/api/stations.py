from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import Station, RailwayZone, RailwayDivision
from app.schemas.schemas import StationCreate, StationResponse

router = APIRouter(prefix="/stations", tags=["Stations"])

@router.get("", response_model=List[StationResponse])
def get_stations(
    zone_id: Optional[int] = Query(None),
    division_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Station)
    if zone_id:
        query = query.filter(Station.zone_id == zone_id)
    if division_id:
        query = query.filter(Station.division_id == division_id)
    if search:
        query = query.filter(
            (Station.code.ilike(f"%{search}%")) |
            (Station.name.ilike(f"%{search}%"))
        )

    stations = query.order_by(Station.name).all()
    results = []
    for s in stations:
        results.append({
            "id": s.id,
            "code": s.code,
            "name": s.name,
            "zone_id": s.zone_id,
            "division_id": s.division_id,
            "state": s.state,
            "latitude": s.latitude,
            "longitude": s.longitude,
            "number_of_platforms": s.number_of_platforms,
            "number_of_tracks": s.number_of_tracks,
            "loop_lines": s.loop_lines,
            "category": s.category,
            "electrification": s.electrification,
            "is_junction": s.is_junction,
            "verified": s.verified,
            "zone_code": s.zone.code if s.zone else None,
            "division_code": s.division.code if s.division else None,
            "created_at": s.created_at
        })
    return results

@router.post("", response_model=StationResponse)
def create_station(payload: StationCreate, db: Session = Depends(get_db)):
    existing = db.query(Station).filter(Station.code == payload.code.upper()).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Station code '{payload.code}' already exists")

    stn = Station(
        code=payload.code.upper(),
        name=payload.name,
        zone_id=payload.zone_id,
        division_id=payload.division_id,
        state=payload.state,
        latitude=payload.latitude,
        longitude=payload.longitude,
        number_of_platforms=payload.number_of_platforms,
        number_of_tracks=payload.number_of_tracks,
        loop_lines=payload.loop_lines,
        category=payload.category,
        electrification=payload.electrification,
        is_junction=payload.is_junction,
        verified=payload.verified
    )
    db.add(stn)
    db.commit()
    db.refresh(stn)

    return {
        "id": stn.id,
        "code": stn.code,
        "name": stn.name,
        "zone_id": stn.zone_id,
        "division_id": stn.division_id,
        "state": stn.state,
        "latitude": stn.latitude,
        "longitude": stn.longitude,
        "number_of_platforms": stn.number_of_platforms,
        "number_of_tracks": stn.number_of_tracks,
        "loop_lines": stn.loop_lines,
        "category": stn.category,
        "electrification": stn.electrification,
        "is_junction": stn.is_junction,
        "verified": stn.verified,
        "zone_code": stn.zone.code if stn.zone else None,
        "division_code": stn.division.code if stn.division else None,
        "created_at": stn.created_at
    }
