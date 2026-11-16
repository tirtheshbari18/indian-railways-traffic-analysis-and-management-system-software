from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import Corridor, CorridorStation, Train, TrainStop, CrossingEvent, OvertakingEvent
from app.services.crossing_engine import time_to_minutes

router = APIRouter(prefix="/timeline", tags=["Traffic Timeline"])

CATEGORY_COLORS = {
    "Vande Bharat": "#6366f1", # Indigo / Violet
    "Rajdhani": "#ef4444",     # Red
    "Shatabdi": "#0ea5e9",     # Sky Blue
    "Superfast": "#10b981",    # Emerald
    "Mail/Express": "#f59e0b", # Amber
    "Passenger": "#8b5cf6",    # Purple
    "Freight": "#854d0e"       # Brown
}

@router.get("/corridor/{corridor_id}")
def get_corridor_timeline(
    corridor_id: int,
    train_number: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    weekday: Optional[int] = Query(None), # 0=Mon, 6=Sun
    event_type: Optional[str] = Query(None), # "all", "crossing", "overtaking", "halt"
    db: Session = Depends(get_db)
):
    corridor = db.query(Corridor).filter(Corridor.id == corridor_id).first()
    if not corridor:
        raise HTTPException(status_code=404, detail="Corridor not found")

    corridor_stations = (
        db.query(CorridorStation)
        .filter(CorridorStation.corridor_id == corridor_id)
        .order_by(CorridorStation.sequence_number)
        .all()
    )

    station_dict = {}
    stations_list = []
    for cs in corridor_stations:
        stn = cs.station
        station_dict[cs.station_id] = {
            "station_id": cs.station_id,
            "code": stn.code,
            "name": stn.name,
            "distance_km": cs.distance_from_origin_km,
            "sequence": cs.sequence_number
        }
        stations_list.append(station_dict[cs.station_id])

    station_ids = list(station_dict.keys())
    all_stops = (
        db.query(TrainStop)
        .filter(TrainStop.station_id.in_(station_ids))
        .order_by(TrainStop.train_id, TrainStop.sequence_number)
        .all()
    )

    stops_by_train: Dict[int, List[TrainStop]] = {}
    for st in all_stops:
        stops_by_train.setdefault(st.train_id, []).append(st)

    trajectories = []
    halts_list = []

    for train_id, stops in stops_by_train.items():
        if len(stops) < 2:
            continue

        train = db.query(Train).filter(Train.id == train_id).first()
        if not train:
            continue

        # Filters
        if train_number and train_number not in train.train_number:
            continue
        if category and train.train_category != category:
            continue
        if weekday is not None and len(train.operating_days) > weekday:
            if train.operating_days[weekday] != '1':
                continue

        # Filter stops strictly belonging to this corridor
        valid_stops = [s for s in stops if s.station_id in station_dict]
        if len(valid_stops) < 2:
            continue

        # Determine direction
        first_d = station_dict[valid_stops[0].station_id]["distance_km"]
        last_d = station_dict[valid_stops[-1].station_id]["distance_km"]
        direction = "DOWN" if last_d > first_d else "UP"

        points = []
        for s in valid_stops:
            s_meta = station_dict[s.station_id]
            arr_min = time_to_minutes(s.arrival_time or s.departure_time)
            dep_min = time_to_minutes(s.departure_time or s.arrival_time)

            if arr_min is None or dep_min is None:
                continue

            points.append({
                "station_id": s.station_id,
                "station_code": s_meta["code"],
                "station_name": s_meta["name"],
                "distance_km": s_meta["distance_km"],
                "arr_minute": arr_min,
                "dep_minute": dep_min,
                "arr_time": s.arrival_time,
                "dep_time": s.departure_time,
                "halt_minutes": s.halt_duration_minutes,
                "platform": s.platform_number,
                "is_through_pass": s.is_through_pass or (s.halt_duration_minutes == 0 and bool(s.arrival_time))
            })

            if s.halt_duration_minutes > 0:
                halts_list.append({
                    "type": "halt",
                    "train_id": train.id,
                    "train_number": train.train_number,
                    "train_name": train.train_name,
                    "station_code": s_meta["code"],
                    "station_name": s_meta["name"],
                    "distance_km": s_meta["distance_km"],
                    "start_minute": arr_min,
                    "end_minute": dep_min,
                    "start_time": s.arrival_time,
                    "end_time": s.departure_time,
                    "duration_minutes": s.halt_duration_minutes,
                    "platform": s.platform_number
                })

        if len(points) >= 2:
            trajectories.append({
                "train_id": train.id,
                "train_number": train.train_number,
                "train_name": train.train_name,
                "train_category": train.train_category,
                "direction": direction,
                "color": CATEGORY_COLORS.get(train.train_category, "#64748b"),
                "scheduled_speed_kmh": train.scheduled_speed_kmh,
                "points": points
            })

    # Retrieve Crossings and Overtakes for this corridor
    crossings = (
        db.query(CrossingEvent)
        .filter(CrossingEvent.corridor_id == corridor_id)
        .all()
    )
    crossing_markers = []
    for c in crossings:
        # Distance calculation
        dist = 0.0
        if c.station_id in station_dict:
            dist = station_dict[c.station_id]["distance_km"]
        elif c.section_from_station_id in station_dict and c.section_to_station_id in station_dict:
            d1 = station_dict[c.section_from_station_id]["distance_km"]
            d2 = station_dict[c.section_to_station_id]["distance_km"]
            dist = round((d1 + d2) / 2, 1)

        t_min = time_to_minutes(c.scheduled_crossing_time) or 0
        loc = c.station.name if c.station else f"{c.section_from.code}–{c.section_to.code}" if (c.section_from and c.section_to) else "Section"
        crossing_markers.append({
            "type": "crossing",
            "id": c.id,
            "time_minute": t_min,
            "time_str": c.scheduled_crossing_time,
            "distance_km": dist,
            "location": loc,
            "train1_number": c.train1.train_number if c.train1 else "T1",
            "train1_name": c.train1.train_name if c.train1 else "",
            "train2_number": c.train2.train_number if c.train2 else "T2",
            "train2_name": c.train2.train_name if c.train2 else "",
            "verification_status": c.verification_status,
            "notes": c.notes
        })

    overtakes = (
        db.query(OvertakingEvent)
        .filter(OvertakingEvent.corridor_id == corridor_id)
        .all()
    )
    overtaking_markers = []
    for o in overtakes:
        dist = 0.0
        if o.station_id in station_dict:
            dist = station_dict[o.station_id]["distance_km"]
        elif o.section_from_station_id in station_dict and o.section_to_station_id in station_dict:
            d1 = station_dict[o.section_from_station_id]["distance_km"]
            d2 = station_dict[o.section_to_station_id]["distance_km"]
            dist = round((d1 + d2) / 2, 1)

        t_min = time_to_minutes(o.scheduled_overtake_time) or 0
        loc = o.station.name if o.station else f"{o.section_from.code}–{o.section_to.code}" if (o.section_from and o.section_to) else "Section"
        overtaking_markers.append({
            "type": "overtaking",
            "id": o.id,
            "time_minute": t_min,
            "time_str": o.scheduled_overtake_time,
            "distance_km": dist,
            "location": loc,
            "overtaking_number": o.overtaking_train.train_number if o.overtaking_train else "T2",
            "overtaking_name": o.overtaking_train.train_name if o.overtaking_train else "",
            "overtaken_number": o.overtaken_train.train_number if o.overtaken_train else "T1",
            "overtaken_name": o.overtaken_train.train_name if o.overtaken_train else "",
            "overtaken_halt_minutes": o.overtaken_halt_minutes,
            "verification_status": o.verification_status,
            "notes": o.notes
        })

    # Apply event_type filter
    events_payload = []
    if not event_type or event_type in ["all", "crossing"]:
        events_payload.extend(crossing_markers)
    if not event_type or event_type in ["all", "overtaking"]:
        events_payload.extend(overtaking_markers)
    if not event_type or event_type in ["all", "halt"]:
        events_payload.extend(halts_list)

    return {
        "corridor_id": corridor.id,
        "corridor_name": corridor.name,
        "total_distance_km": corridor.total_distance_km,
        "stations": stations_list,
        "trajectories": trajectories,
        "crossings": crossing_markers,
        "overtakings": overtaking_markers,
        "halts": halts_list
    }
