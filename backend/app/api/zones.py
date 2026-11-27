from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import RailwayZone, RailwayDivision, Station, Train
from app.schemas.schemas import RailwayZoneResponse, RailwayDivisionResponse

router = APIRouter(prefix="/zones", tags=["Railway Zones & Divisions"])

@router.get("", response_model=List[RailwayZoneResponse])
def get_zones(db: Session = Depends(get_db)):
    zones = db.query(RailwayZone).order_by(RailwayZone.code).all()
    results = []
    for z in zones:
        stn_cnt = db.query(Station).filter(Station.zone_id == z.id).count()
        divs = db.query(RailwayDivision).filter(RailwayDivision.zone_id == z.id).all()
        div_list = [{"id": d.id, "code": d.code, "name": d.name, "headquarters": d.headquarters, "route_km": d.route_km} for d in divs]
        
        # Count trains that originate, terminate or touch stations in this zone
        z_stn_ids = [s.id for s in z.stations]
        trn_cnt = db.query(Train).filter(
            (Train.origin_station_id.in_(z_stn_ids)) | 
            (Train.destination_station_id.in_(z_stn_ids))
        ).count() if z_stn_ids else 0

        results.append({
            "id": z.id,
            "code": z.code,
            "name": z.name,
            "headquarters": z.headquarters,
            "route_km": z.route_km,
            "stations_count": stn_cnt,
            "trains_count": trn_cnt,
            "divisions_count": len(divs),
            "divisions": div_list,
            "created_at": z.created_at
        })
    return results

@router.get("/divisions", response_model=List[RailwayDivisionResponse])
def get_divisions(
    zone_code: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(RailwayDivision)
    if zone_code:
        z = db.query(RailwayZone).filter(RailwayZone.code == zone_code.upper()).first()
        if z:
            query = query.filter(RailwayDivision.zone_id == z.id)

    divisions = query.order_by(RailwayDivision.code).all()
    results = []
    for d in divisions:
        stn_cnt = db.query(Station).filter(Station.division_id == d.id).count()
        results.append({
            "id": d.id,
            "zone_id": d.zone_id,
            "code": d.code,
            "name": d.name,
            "headquarters": d.headquarters,
            "route_km": d.route_km,
            "zone_code": d.zone.code if d.zone else None,
            "zone_name": d.zone.name if d.zone else None,
            "stations_count": stn_cnt,
            "created_at": d.created_at
        })
    return results

@router.get("/{code}", response_model=RailwayZoneResponse)
def get_zone_by_code(code: str, db: Session = Depends(get_db)):
    z = db.query(RailwayZone).filter(RailwayZone.code == code.upper()).first()
    if not z:
        raise HTTPException(status_code=404, detail=f"Railway zone '{code}' not found")
    
    stn_cnt = db.query(Station).filter(Station.zone_id == z.id).count()
    divs = db.query(RailwayDivision).filter(RailwayDivision.zone_id == z.id).all()
    div_list = [{"id": d.id, "code": d.code, "name": d.name, "headquarters": d.headquarters, "route_km": d.route_km} for d in divs]
    
    z_stn_ids = [s.id for s in z.stations]
    trn_cnt = db.query(Train).filter(
        (Train.origin_station_id.in_(z_stn_ids)) | 
        (Train.destination_station_id.in_(z_stn_ids))
    ).count() if z_stn_ids else 0

    return {
        "id": z.id,
        "code": z.code,
        "name": z.name,
        "headquarters": z.headquarters,
        "route_km": z.route_km,
        "stations_count": stn_cnt,
        "trains_count": trn_cnt,
        "divisions_count": len(divs),
        "divisions": div_list,
        "created_at": z.created_at
    }
