import math
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import Corridor, CorridorStation, Station, Train, TrainStop
from app.services.crossing_engine import time_to_minutes, minutes_to_time

router = APIRouter(prefix="/map", tags=["Railway Network Map"])

def calculate_bearing(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    # Calculate compass bearing in degrees
    d_lon = math.radians(lng2 - lng1)
    y = math.sin(d_lon) * math.cos(math.radians(lat2))
    x = math.cos(math.radians(lat1)) * math.sin(math.radians(lat2)) - \
        math.sin(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.cos(d_lon)
    bearing = math.degrees(math.atan2(y, x))
    return (bearing + 360) % 360

@router.get("/network")
def get_railway_network(
    corridor_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Corridor)
    if corridor_id:
        query = query.filter(Corridor.id == corridor_id)
    corridors = query.all()

    corridor_features = []
    all_stations_map = {}

    for c in corridors:
        cs_list = (
            db.query(CorridorStation)
            .filter(CorridorStation.corridor_id == c.id)
            .order_by(CorridorStation.sequence_number)
            .all()
        )

        line_coords = []
        c_stations = []
        for cs in cs_list:
            s = cs.station
            coord = [s.latitude, s.longitude]
            line_coords.append(coord)

            stn_data = {
                "id": s.id,
                "code": s.code,
                "name": s.name,
                "latitude": s.latitude,
                "longitude": s.longitude,
                "platforms": s.number_of_platforms,
                "tracks": s.number_of_tracks,
                "loops": s.loop_lines,
                "category": s.category,
                "electrification": s.electrification,
                "is_junction": s.is_junction,
                "verified": s.verified,
                "zone_code": s.zone.code if s.zone else "",
                "division_code": s.division.code if s.division else "",
                "distance_from_origin": cs.distance_from_origin_km
            }
            c_stations.append(stn_data)
            all_stations_map[s.id] = stn_data

        corridor_features.append({
            "id": c.id,
            "code": c.code,
            "name": c.name,
            "line_type": c.line_type,
            "max_speed": c.max_permissible_speed,
            "total_distance_km": c.total_distance_km,
            "coordinates": line_coords,
            "stations": c_stations
        })

    return {
        "corridors": corridor_features,
        "unique_stations": list(all_stations_map.values())
    }

@router.get("/train-positions")
def get_active_train_positions(
    minute_of_day: int = Query(540, description="Minute of the day 0-1439 (e.g. 540 = 09:00 AM)"),
    corridor_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Corridor)
    if corridor_id:
        query = query.filter(Corridor.id == corridor_id)
    corridors = query.all()

    active_trains = []

    for c in corridors:
        cs_list = (
            db.query(CorridorStation)
            .filter(CorridorStation.corridor_id == c.id)
            .order_by(CorridorStation.sequence_number)
            .all()
        )
        if len(cs_list) < 2:
            continue

        stn_lookup = {cs.station_id: cs for cs in cs_list}
        stn_ids = list(stn_lookup.keys())

        # Retrieve trains stopping in this corridor
        stops = (
            db.query(TrainStop)
            .filter(TrainStop.station_id.in_(stn_ids))
            .order_by(TrainStop.train_id, TrainStop.sequence_number)
            .all()
        )

        stops_by_train: Dict[int, List[TrainStop]] = {}
        for s in stops:
            stops_by_train.setdefault(s.train_id, []).append(s)

        for train_id, t_stops in stops_by_train.items():
            if len(t_stops) < 2:
                continue

            train = db.query(Train).filter(Train.id == train_id).first()
            if not train:
                continue

            # Determine direction
            first_cs = stn_lookup[t_stops[0].station_id]
            last_cs = stn_lookup[t_stops[-1].station_id]
            direction = "DOWN" if last_cs.distance_from_origin_km > first_cs.distance_from_origin_km else "UP"

            # Check if train is active at minute_of_day
            start_min = time_to_minutes(t_stops[0].departure_time or t_stops[0].arrival_time)
            end_min = time_to_minutes(t_stops[-1].arrival_time or t_stops[-1].departure_time)

            if start_min is None or end_min is None or not (start_min <= minute_of_day <= end_min):
                continue

            # Find exact position along stops
            found_position = None
            for idx in range(len(t_stops)):
                curr_stop = t_stops[idx]
                curr_cs = stn_lookup[curr_stop.station_id]
                curr_stn = curr_cs.station

                arr_m = time_to_minutes(curr_stop.arrival_time or curr_stop.departure_time)
                dep_m = time_to_minutes(curr_stop.departure_time or curr_stop.arrival_time)

                # 1. Halted at station
                if arr_m is not None and dep_m is not None and arr_m <= minute_of_day <= dep_m:
                    found_position = {
                        "train_id": train.id,
                        "train_number": train.train_number,
                        "train_name": train.train_name,
                        "category": train.train_category,
                        "direction": direction,
                        "corridor_id": c.id,
                        "corridor_code": c.code,
                        "latitude": curr_stn.latitude,
                        "longitude": curr_stn.longitude,
                        "status": f"Halted at {curr_stn.code} (PF-{curr_stop.platform_number})",
                        "current_station": curr_stn.name,
                        "next_station": t_stops[idx+1].station.name if idx+1 < len(t_stops) else "Destination",
                        "current_speed_kmh": 0,
                        "bearing": 0.0,
                        "is_halted": True,
                        "verification_status": "Simulated (WTT Timetable Exact Match)"
                    }
                    break

                # 2. Moving between curr_stop and next_stop
                if idx < len(t_stops) - 1:
                    next_stop = t_stops[idx + 1]
                    next_cs = stn_lookup[next_stop.station_id]
                    next_stn = next_cs.station

                    dep_m1 = time_to_minutes(curr_stop.departure_time or curr_stop.arrival_time)
                    arr_m2 = time_to_minutes(next_stop.arrival_time or next_stop.departure_time)

                    if dep_m1 is not None and arr_m2 is not None and dep_m1 < minute_of_day < arr_m2:
                        frac = (minute_of_day - dep_m1) / (arr_m2 - dep_m1)
                        # Interpolate latitude and longitude
                        curr_lat = curr_stn.latitude + frac * (next_stn.latitude - curr_stn.latitude)
                        curr_lng = curr_stn.longitude + frac * (next_stn.longitude - curr_stn.longitude)

                        bearing = calculate_bearing(curr_stn.latitude, curr_stn.longitude, next_stn.latitude, next_stn.longitude)
                        dist_section = abs(next_cs.distance_from_origin_km - curr_cs.distance_from_origin_km)
                        time_hours = (arr_m2 - dep_m1) / 60.0
                        spd = round(dist_section / max(0.01, time_hours), 1)

                        found_position = {
                            "train_id": train.id,
                            "train_number": train.train_number,
                            "train_name": train.train_name,
                            "category": train.train_category,
                            "direction": direction,
                            "corridor_id": c.id,
                            "corridor_code": c.code,
                            "latitude": round(curr_lat, 6),
                            "longitude": round(curr_lng, 6),
                            "status": f"Running: {curr_stn.code} → {next_stn.code}",
                            "current_station": curr_stn.name,
                            "next_station": next_stn.name,
                            "current_speed_kmh": spd,
                            "bearing": round(bearing, 1),
                            "is_halted": False,
                            "verification_status": "Simulated (Trajectory Section Interpolation)"
                        }
                        break

            if found_position:
                active_trains.append(found_position)

    return {
        "time_minute": minute_of_day,
        "time_str": minutes_to_time(minute_of_day),
        "active_trains_count": len(active_trains),
        "trains": active_trains
    }
