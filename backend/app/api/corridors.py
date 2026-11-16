import io
import csv
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import Corridor, CorridorStation, Station, RailwayZone
from app.schemas.schemas import CorridorCreate, CorridorResponse

router = APIRouter(prefix="/corridors", tags=["Corridors"])

@router.get("", response_model=List[CorridorResponse])
def get_corridors(
    zone_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Corridor)
    if zone_id:
        query = query.filter(Corridor.zone_id == zone_id)
    corridors = query.all()

    results = []
    for c in corridors:
        orig = c.origin_station
        dest = c.destination_station
        results.append({
            "id": c.id,
            "code": c.code,
            "name": c.name,
            "zone_id": c.zone_id,
            "origin_station_id": c.origin_station_id,
            "destination_station_id": c.destination_station_id,
            "origin_station_code": orig.code if orig else None,
            "origin_station_name": orig.name if orig else None,
            "destination_station_code": dest.code if dest else None,
            "destination_station_name": dest.name if dest else None,
            "total_distance_km": c.total_distance_km,
            "line_type": c.line_type,
            "max_permissible_speed": c.max_permissible_speed,
            "description": c.description,
            "created_at": c.created_at,
            "corridor_stations": []
        })
    return results

@router.get("/{corridor_id}", response_model=CorridorResponse)
def get_corridor(corridor_id: int, db: Session = Depends(get_db)):
    c = db.query(Corridor).filter(Corridor.id == corridor_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Corridor not found")

    stations = (
        db.query(CorridorStation)
        .filter(CorridorStation.corridor_id == corridor_id)
        .order_by(CorridorStation.sequence_number)
        .all()
    )

    formatted_stations = []
    for cs in stations:
        stn = cs.station
        formatted_stations.append({
            "id": cs.id,
            "corridor_id": cs.corridor_id,
            "station_id": cs.station_id,
            "sequence_number": cs.sequence_number,
            "distance_from_origin_km": cs.distance_from_origin_km,
            "inter_station_distance_km": cs.inter_station_distance_km,
            "speed_limit_kmh": cs.speed_limit_kmh,
            "tracks_count": cs.tracks_count,
            "station": {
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
                "division_code": stn.division.code if stn.division else None
            }
        })

    orig = c.origin_station
    dest = c.destination_station

    return {
        "id": c.id,
        "code": c.code,
        "name": c.name,
        "zone_id": c.zone_id,
        "origin_station_id": c.origin_station_id,
        "destination_station_id": c.destination_station_id,
        "origin_station_code": orig.code if orig else None,
        "origin_station_name": orig.name if orig else None,
        "destination_station_code": dest.code if dest else None,
        "destination_station_name": dest.name if dest else None,
        "total_distance_km": c.total_distance_km,
        "line_type": c.line_type,
        "max_permissible_speed": c.max_permissible_speed,
        "description": c.description,
        "created_at": c.created_at,
        "corridor_stations": formatted_stations
    }

@router.post("", response_model=CorridorResponse)
def create_corridor(payload: CorridorCreate, db: Session = Depends(get_db)):
    existing = db.query(Corridor).filter(Corridor.code == payload.code).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Corridor code '{payload.code}' already exists")

    orig = db.query(Station).filter(Station.id == payload.origin_station_id).first()
    dest = db.query(Station).filter(Station.id == payload.destination_station_id).first()
    if not orig or not dest:
        raise HTTPException(status_code=400, detail="Invalid origin or destination station ID")

    new_corr = Corridor(
        code=payload.code,
        name=payload.name,
        zone_id=payload.zone_id,
        origin_station_id=payload.origin_station_id,
        destination_station_id=payload.destination_station_id,
        total_distance_km=payload.total_distance_km,
        line_type=payload.line_type,
        max_permissible_speed=payload.max_permissible_speed,
        description=payload.description
    )
    db.add(new_corr)
    db.commit()
    db.refresh(new_corr)

    # Automatically add origin as sequence 1 and destination if provided
    if payload.station_ids_in_order:
        prev_dist = 0.0
        step = payload.total_distance_km / max(1, len(payload.station_ids_in_order) - 1)
        for idx, s_id in enumerate(payload.station_ids_in_order):
            curr_dist = round(idx * step, 2)
            cs = CorridorStation(
                corridor_id=new_corr.id,
                station_id=s_id,
                sequence_number=idx + 1,
                distance_from_origin_km=curr_dist,
                inter_station_distance_km=round(curr_dist - prev_dist, 2),
                speed_limit_kmh=payload.max_permissible_speed
            )
            prev_dist = curr_dist
            db.add(cs)
        db.commit()

    return get_corridor(new_corr.id, db)

@router.put("/{corridor_id}", response_model=CorridorResponse)
def update_corridor(corridor_id: int, payload: CorridorBase, db: Session = Depends(get_db)):
    c = db.query(Corridor).filter(Corridor.id == corridor_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Corridor not found")

    c.name = payload.name
    c.line_type = payload.line_type
    c.max_permissible_speed = payload.max_permissible_speed
    c.description = payload.description
    c.total_distance_km = payload.total_distance_km
    db.commit()
    db.refresh(c)
    return get_corridor(corridor_id, db)

@router.post("/{corridor_id}/stations")
def add_station_to_corridor(
    corridor_id: int,
    station_id: int = Query(...),
    sequence_number: int = Query(...),
    distance_from_origin_km: float = Query(...),
    db: Session = Depends(get_db)
):
    c = db.query(Corridor).filter(Corridor.id == corridor_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Corridor not found")

    stn = db.query(Station).filter(Station.id == station_id).first()
    if not stn:
        raise HTTPException(status_code=404, detail="Station not found")

    # Shift higher sequences if sequence already taken
    existing_seq = (
        db.query(CorridorStation)
        .filter(CorridorStation.corridor_id == corridor_id, CorridorStation.sequence_number == sequence_number)
        .first()
    )
    if existing_seq:
        higher_stations = (
            db.query(CorridorStation)
            .filter(CorridorStation.corridor_id == corridor_id, CorridorStation.sequence_number >= sequence_number)
            .order_by(CorridorStation.sequence_number.desc())
            .all()
        )
        for hs in higher_stations:
            hs.sequence_number += 1
        db.flush()

    new_cs = CorridorStation(
        corridor_id=corridor_id,
        station_id=station_id,
        sequence_number=sequence_number,
        distance_from_origin_km=distance_from_origin_km,
        inter_station_distance_km=0.0,
        speed_limit_kmh=c.max_permissible_speed
    )
    db.add(new_cs)
    db.commit()

    return {"message": f"Station {stn.code} added to corridor {c.name} at sequence {sequence_number}"}

@router.get("/{corridor_id}/export-csv")
def export_corridor_csv(corridor_id: int, db: Session = Depends(get_db)):
    c = db.query(Corridor).filter(Corridor.id == corridor_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Corridor not found")

    stations = (
        db.query(CorridorStation)
        .filter(CorridorStation.corridor_id == corridor_id)
        .order_by(CorridorStation.sequence_number)
        .all()
    )

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Sequence", "Station Code", "Station Name", "Distance (km)",
        "Inter Distance (km)", "Platforms", "Tracks", "Loop Lines",
        "Latitude", "Longitude", "Zone", "Division"
    ])

    for cs in stations:
        st = cs.station
        writer.writerow([
            cs.sequence_number,
            st.code,
            st.name,
            cs.distance_from_origin_km,
            cs.inter_station_distance_km,
            st.number_of_platforms,
            st.number_of_tracks,
            st.loop_lines,
            st.latitude,
            st.longitude,
            st.zone.code if st.zone else "",
            st.division.code if st.division else ""
        ])

    csv_data = output.getvalue()
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={c.code}_stations.csv"}
    )
