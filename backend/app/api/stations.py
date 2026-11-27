from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import Station, RailwayZone, RailwayDivision, StationPlatform, StationAlias
from app.schemas.schemas import StationCreate, StationResponse

router = APIRouter(prefix="/stations", tags=["Stations"])

@router.get("", response_model=List[StationResponse])
def get_stations(
    zone_id: Optional[int] = Query(None),
    division_id: Optional[int] = Query(None),
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(100),
    offset: int = Query(0),
    db: Session = Depends(get_db)
):
    query = db.query(Station)
    if zone_id:
        query = query.filter(Station.zone_id == zone_id)
    if division_id:
        query = query.filter(Station.division_id == division_id)
    if category and category.lower() != "all":
        query = query.filter(Station.category.ilike(f"%{category}%"))
    if search:
        query = query.filter(
            (Station.code.ilike(f"%{search}%")) |
            (Station.name.ilike(f"%{search}%")) |
            (Station.district.ilike(f"%{search}%")) |
            (Station.state.ilike(f"%{search}%"))
        )

    stations = query.order_by(Station.name).offset(offset).limit(limit).all()
    results = []
    for s in stations:
        pfs = [{"id": p.id, "station_id": p.station_id, "platform_number": p.platform_number, "identification": p.identification, "length_meters": p.length_meters, "platform_type": p.platform_type, "is_electrified": p.is_electrified, "line_number": p.line_number, "verified": p.verified, "source": p.source} for p in s.platforms]
        aliases = [{"id": a.id, "station_id": a.station_id, "alias_code": a.alias_code, "alias_name": a.alias_name, "is_historical": a.is_historical} for a in s.aliases]

        results.append({
            "id": s.id,
            "code": s.code,
            "name": s.name,
            "zone_id": s.zone_id,
            "division_id": s.division_id,
            "state": s.state,
            "district": s.district,
            "city": s.city,
            "latitude": s.latitude,
            "longitude": s.longitude,
            "elevation": s.elevation,
            "number_of_platforms": s.number_of_platforms,
            "number_of_tracks": s.number_of_tracks,
            "loop_lines": s.loop_lines,
            "category": s.category,
            "station_type": s.station_type,
            "track_gauge": s.track_gauge,
            "electrification": s.electrification,
            "is_junction": s.is_junction,
            "previous_station_code": s.previous_station_code,
            "next_station_code": s.next_station_code,
            "distance_from_previous_km": s.distance_from_previous_km,
            "distance_to_next_km": s.distance_to_next_km,
            "verified": s.verified,
            "source_reference": s.source_reference,
            "zone_code": s.zone.code if s.zone else None,
            "zone_name": s.zone.name if s.zone else None,
            "division_code": s.division.code if s.division else None,
            "division_name": s.division.name if s.division else None,
            "platforms": pfs,
            "aliases": aliases,
            "created_at": s.created_at
        })
    return results

@router.get("/{identifier}", response_model=StationResponse)
def get_station(identifier: str, db: Session = Depends(get_db)):
    stn = None
    if identifier.isdigit():
        stn = db.query(Station).filter(Station.id == int(identifier)).first()
    if not stn:
        stn = db.query(Station).filter(Station.code == identifier.strip().upper()).first()
    if not stn:
        # Check alias
        alias = db.query(StationAlias).filter(StationAlias.alias_code == identifier.strip().upper()).first()
        if alias:
            stn = alias.station

    if not stn:
        raise HTTPException(status_code=404, detail=f"Station '{identifier}' not found")

    pfs = [{"id": p.id, "station_id": p.station_id, "platform_number": p.platform_number, "identification": p.identification, "length_meters": p.length_meters, "platform_type": p.platform_type, "is_electrified": p.is_electrified, "line_number": p.line_number, "verified": p.verified, "source": p.source} for p in stn.platforms]
    aliases = [{"id": a.id, "station_id": a.station_id, "alias_code": a.alias_code, "alias_name": a.alias_name, "is_historical": a.is_historical} for a in stn.aliases]

    return {
        "id": stn.id,
        "code": stn.code,
        "name": stn.name,
        "zone_id": stn.zone_id,
        "division_id": stn.division_id,
        "state": stn.state,
        "district": stn.district,
        "city": stn.city,
        "latitude": stn.latitude,
        "longitude": stn.longitude,
        "elevation": stn.elevation,
        "number_of_platforms": stn.number_of_platforms,
        "number_of_tracks": stn.number_of_tracks,
        "loop_lines": stn.loop_lines,
        "category": stn.category,
        "station_type": stn.station_type,
        "track_gauge": stn.track_gauge,
        "electrification": stn.electrification,
        "is_junction": stn.is_junction,
        "previous_station_code": stn.previous_station_code,
        "next_station_code": stn.next_station_code,
        "distance_from_previous_km": stn.distance_from_previous_km,
        "distance_to_next_km": stn.distance_to_next_km,
        "verified": stn.verified,
        "source_reference": stn.source_reference,
        "zone_code": stn.zone.code if stn.zone else None,
        "zone_name": stn.zone.name if stn.zone else None,
        "division_code": stn.division.code if stn.division else None,
        "division_name": stn.division.name if stn.division else None,
        "platforms": pfs,
        "aliases": aliases,
        "created_at": stn.created_at
    }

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
        district=payload.district,
        city=payload.city,
        latitude=payload.latitude,
        longitude=payload.longitude,
        elevation=payload.elevation,
        number_of_platforms=payload.number_of_platforms,
        number_of_tracks=payload.number_of_tracks,
        loop_lines=payload.loop_lines,
        category=payload.category,
        station_type=payload.station_type,
        track_gauge=payload.track_gauge,
        electrification=payload.electrification,
        is_junction=payload.is_junction,
        verified=payload.verified,
        source_reference=payload.source_reference
    )
    db.add(stn)
    db.commit()
    db.refresh(stn)

    return get_station(str(stn.id), db)
