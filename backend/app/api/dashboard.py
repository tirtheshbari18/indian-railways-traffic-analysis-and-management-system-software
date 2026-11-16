from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from app.core.database import get_db
from app.models.database_models import (
    RailwayZone, RailwayDivision, Station, Corridor, CorridorStation,
    Train, CrossingEvent, OvertakingEvent, StationYardEvent, TrainMovement
)
from app.schemas.schemas import DashboardStatsResponse

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/filters")
def get_dashboard_filters(db: Session = Depends(get_db)):
    zones = db.query(RailwayZone).all()
    divisions = db.query(RailwayDivision).all()
    corridors = db.query(Corridor).all()

    return {
        "zones": [{"id": z.id, "code": z.code, "name": z.name} for z in zones],
        "divisions": [{"id": d.id, "code": d.code, "name": d.name, "zone_id": d.zone_id} for d in divisions],
        "corridors": [{"id": c.id, "code": c.code, "name": c.name, "zone_id": c.zone_id} for c in corridors]
    }

@router.get("/stats", response_model=DashboardStatsResponse)
def get_dashboard_stats(
    zone_id: Optional[int] = Query(None),
    division_id: Optional[int] = Query(None),
    corridor_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    train_query = db.query(Train)
    station_query = db.query(Station)
    corridor_query = db.query(Corridor)
    crossing_query = db.query(CrossingEvent)
    overtaking_query = db.query(OvertakingEvent)
    yard_query = db.query(StationYardEvent)

    if zone_id:
        station_query = station_query.filter(Station.zone_id == zone_id)
        corridor_query = corridor_query.filter(Corridor.zone_id == zone_id)
    if division_id:
        station_query = station_query.filter(Station.division_id == division_id)
    if corridor_id:
        crossing_query = crossing_query.filter(CrossingEvent.corridor_id == corridor_id)
        overtaking_query = overtaking_query.filter(OvertakingEvent.corridor_id == corridor_id)

    total_trains = train_query.count()
    total_stations = station_query.count()
    total_corridors = corridor_query.count()

    crossing_count = crossing_query.count()
    overtaking_count = overtaking_query.count()
    yard_count = yard_query.count()

    # Overtaken train events count
    overtaken_count = db.query(OvertakingEvent.overtaken_train_id).distinct().count()

    # Daily train movements: sum of active daily trains * stops/sections
    daily_movements = total_trains * 8

    # Data verification summary across crossings, overtakings, yard
    verified_count = (
        db.query(CrossingEvent).filter(CrossingEvent.verification_status == "Verified").count() +
        db.query(OvertakingEvent).filter(OvertakingEvent.verification_status == "Verified").count() +
        db.query(StationYardEvent).filter(StationYardEvent.verification_status == "Verified").count()
    )
    predicted_count = (
        db.query(CrossingEvent).filter(CrossingEvent.verification_status == "Predicted").count() +
        db.query(OvertakingEvent).filter(OvertakingEvent.verification_status == "Predicted").count()
    )
    simulated_count = (
        db.query(CrossingEvent).filter(CrossingEvent.verification_status == "Simulated").count() +
        db.query(OvertakingEvent).filter(OvertakingEvent.verification_status == "Simulated").count()
    )

    # Train category distribution
    cats = db.query(Train.train_category, func.count(Train.id)).group_by(Train.train_category).all()
    cat_distribution = {cat: count for cat, count in cats}

    # Corridor traffic summary
    corridors = corridor_query.all()
    corridor_summary = []
    for c in corridors:
        crossings = db.query(CrossingEvent).filter(CrossingEvent.corridor_id == c.id).count()
        overtakes = db.query(OvertakingEvent).filter(OvertakingEvent.corridor_id == c.id).count()
        stn_count = db.query(CorridorStation).filter(CorridorStation.corridor_id == c.id).count()
        corridor_summary.append({
            "id": c.id,
            "code": c.code,
            "name": c.name,
            "distance_km": c.total_distance_km,
            "station_count": stn_count,
            "crossings": crossings,
            "overtakes": overtakes,
            "max_speed": c.max_permissible_speed
        })

    return {
        "total_trains_registered": total_trains,
        "total_railway_stations": total_stations,
        "total_railway_corridors": total_corridors,
        "daily_train_movements": daily_movements,
        "crossing_events_count": crossing_count,
        "overtaking_events_count": overtaking_count,
        "overtaken_train_events_count": overtaken_count,
        "station_yard_traffic_records": yard_count,
        "data_verification_summary": {
            "Verified": verified_count,
            "Predicted": predicted_count,
            "Simulated": simulated_count
        },
        "train_category_distribution": cat_distribution,
        "corridor_traffic_summary": corridor_summary
    }
