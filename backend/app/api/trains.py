import re
from datetime import datetime
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from app.core.database import get_db
from app.models.database_models import (
    Train, TrainStop, Station, StationAlias, Corridor, TrainRoute,
    TrainLiveStatus, TrainCategory
)
from app.schemas.schemas import (
    TrainCreate, TrainResponse, TrainStopCreate, TrainStopResponse,
    TrainsBetweenStationsResponse, TrainsBetweenStationsItem
)

router = APIRouter(prefix="/trains", tags=["Trains"])

def format_12h(time_24: Optional[str]) -> Optional[str]:
    if not time_24:
        return None
    try:
        parts = time_24.strip().split(":")
        h = int(parts[0])
        m = int(parts[1])
        suffix = "AM" if h < 12 else "PM"
        h_12 = h if (h == 12 or h == 0) else h % 12
        if h == 0:
            h_12 = 12
        return f"{h_12:02d}:{m:02d} {suffix}"
    except Exception:
        return time_24

def resolve_station(code_or_name: str, db: Session) -> Optional[Station]:
    key = code_or_name.strip().upper()
    # Check exact station code
    stn = db.query(Station).filter(Station.code == key).first()
    if stn:
        return stn

    # Check station alias
    alias = db.query(StationAlias).filter(StationAlias.alias_code == key).first()
    if alias:
        return alias.station

    # Check station name
    stn_by_name = db.query(Station).filter(Station.name.ilike(f"%{code_or_name.strip()}%")).first()
    return stn_by_name

@router.get("", response_model=List[TrainResponse])
def get_trains(
    category: Optional[str] = Query(None),
    corridor_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(100),
    offset: int = Query(0),
    db: Session = Depends(get_db)
):
    query = db.query(Train)
    if category and category.lower() != "all":
        query = query.filter(Train.train_category.ilike(f"%{category}%"))
    if search:
        query = query.filter(
            or_(
                Train.train_number.ilike(f"%{search}%"),
                Train.train_name.ilike(f"%{search}%"),
                Train.origin_code.ilike(f"%{search}%"),
                Train.destination_code.ilike(f"%{search}%")
            )
        )

    trains = query.order_by(Train.priority, Train.train_number).offset(offset).limit(limit).all()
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
                "distance_from_prev_km": s.distance_from_prev_km,
                "day_count": s.day_count,
                "platform_number": s.platform_number,
                "is_through_pass": s.is_through_pass,
                "is_technical_halt": s.is_technical_halt,
                "line_identifier": s.line_identifier,
                "station_code": stn.code if stn else None,
                "station_name": stn.name if stn else None
            })

        results.append({
            "id": t.id,
            "train_number": t.train_number,
            "train_name": t.train_name,
            "train_category": t.train_category,
            "train_type": t.train_type,
            "origin_station_id": t.origin_station_id,
            "destination_station_id": t.destination_station_id,
            "origin_code": orig.code if orig else t.origin_code,
            "origin_name": orig.name if orig else None,
            "destination_code": dest.code if dest else t.destination_code,
            "destination_name": dest.name if dest else None,
            "frequency": t.frequency,
            "operating_days": t.operating_days,
            "scheduled_speed_kmh": t.scheduled_speed_kmh,
            "max_speed_kmh": t.max_speed_kmh,
            "rake_type": t.rake_type,
            "total_distance_km": t.total_distance_km,
            "duration_hours": t.duration_hours,
            "duration_minutes": t.duration_minutes,
            "return_train_number": t.return_train_number,
            "priority": t.priority,
            "is_cancelled": t.is_cancelled,
            "is_diverted": t.is_diverted,
            "source_reference": t.source_reference,
            "created_at": t.created_at,
            "stops": stops_res
        })
    return results

@router.get("/between-stations", response_model=TrainsBetweenStationsResponse)
def get_trains_between_stations(
    from_station: str = Query(..., description="Source station code or name (e.g. BOR or Boisar)"),
    to_station: str = Query(..., description="Destination station code or name (e.g. DRD or Dahanu Road)"),
    journey_date: Optional[str] = Query(None, description="YYYY-MM-DD journey date"),
    day_of_week: Optional[int] = Query(None, description="0=Monday, 6=Sunday"),
    category: Optional[str] = Query(None, description="Train category filter (e.g. Superfast, MEMU, Suburban Local)"),
    stopping_only: bool = Query(True, description="Only trains that stop at both stations (default: True)"),
    db: Session = Depends(get_db)
):
    from_stn = resolve_station(from_station, db)
    to_stn = resolve_station(to_station, db)

    if not from_stn:
        raise HTTPException(status_code=404, detail=f"Source station '{from_station}' not found in railway master")
    if not to_stn:
        raise HTTPException(status_code=404, detail=f"Destination station '{to_station}' not found in railway master")

    # Determine day index (0=Monday, 6=Sunday)
    calc_day_idx = None
    if day_of_week is not None and 0 <= day_of_week <= 6:
        calc_day_idx = day_of_week
    elif journey_date:
        try:
            dt = datetime.strptime(journey_date, "%Y-%m-%d")
            calc_day_idx = dt.weekday()
        except Exception:
            pass

    # Find all train stops at from_stn
    from_stops = db.query(TrainStop).filter(TrainStop.station_id == from_stn.id).all()
    from_train_map = {fs.train_id: fs for fs in from_stops}

    to_stops = db.query(TrainStop).filter(
        TrainStop.station_id == to_stn.id,
        TrainStop.train_id.in_(list(from_train_map.keys()))
    ).all()

    matched_items: List[TrainsBetweenStationsItem] = []
    stopping_cnt = 0
    pass_cnt = 0

    for ts in to_stops:
        fs = from_train_map.get(ts.train_id)
        if not fs:
            continue

        # Correct direction check: from_station must come BEFORE to_station in route sequence
        if fs.sequence_number >= ts.sequence_number:
            continue

        train = db.query(Train).filter(Train.id == ts.train_id).first()
        if not train:
            continue

        # Check stopping criteria
        is_fs_stopping = not fs.is_through_pass and (fs.halt_duration_minutes > 0 or fs.departure_time is not None)
        is_ts_stopping = not ts.is_through_pass and (ts.halt_duration_minutes > 0 or ts.arrival_time is not None)
        is_both_stopping = is_fs_stopping and is_ts_stopping

        if is_both_stopping:
            stopping_cnt += 1
        else:
            pass_cnt += 1

        if stopping_only and not is_both_stopping:
            continue

        # Category filter
        if category and category.lower() != "all":
            if category.lower() not in train.train_category.lower() and category.lower() not in train.train_type.lower():
                continue

        # Operating days filter
        runs_on_day = True
        if calc_day_idx is not None and len(train.operating_days) == 7:
            runs_on_day = (train.operating_days[calc_day_idx] == "1")
            # If journey date provided and train doesn't run on that day, exclude
            if journey_date and not runs_on_day:
                continue

        # Calculate section distance & duration
        sec_dist = round(max(0.0, (ts.distance_km or 0.0) - (fs.distance_km or 0.0)), 1)
        dep_str = fs.departure_time or fs.arrival_time or "00:00"
        arr_str = ts.arrival_time or ts.departure_time or "00:00"

        # Duration calculation
        dur_h = 0
        dur_m = 0
        try:
            dep_parts = [int(p) for p in dep_str.split(":")]
            arr_parts = [int(p) for p in arr_str.split(":")]
            dep_min = dep_parts[0] * 60 + dep_parts[1]
            arr_min = arr_parts[0] * 60 + arr_parts[1]
            if arr_min < dep_min:
                arr_min += 24 * 60 # Next day arrival
            diff = arr_min - dep_min
            dur_h = diff // 60
            dur_m = diff % 60
        except Exception:
            pass
        dur_formatted = f"{dur_h}h {dur_m}m" if dur_h > 0 else f"{dur_m}m"

        # Intermediate stops in this section
        inter_stops = (
            db.query(TrainStop)
            .filter(
                TrainStop.train_id == train.id,
                TrainStop.sequence_number > fs.sequence_number,
                TrainStop.sequence_number < ts.sequence_number
            )
            .order_by(TrainStop.sequence_number)
            .all()
        )
        inter_list = []
        for ist in inter_stops:
            s_name = ist.station.name if ist.station else ""
            s_code = ist.station.code if ist.station else ""
            inter_list.append({
                "sequence": ist.sequence_number,
                "station_code": s_code,
                "station_name": s_name,
                "arrival_time": ist.arrival_time,
                "departure_time": ist.departure_time,
                "halt_duration": ist.halt_duration_minutes,
                "platform": ist.platform_number,
                "is_through_pass": ist.is_through_pass
            })

        # Check live status
        live_rec = train.live_status
        live_info = None
        if live_rec:
            live_info = {
                "status": live_rec.status,
                "delay_minutes": live_rec.delay_minutes,
                "delay_formatted": "On Time" if live_rec.delay_minutes == 0 else f"Late by {live_rec.delay_minutes} min",
                "current_speed": live_rec.current_speed_kmh,
                "actual_platform": live_rec.actual_platform
            }

        matched_items.append(TrainsBetweenStationsItem(
            train_id=train.id,
            train_number=train.train_number,
            train_name=train.train_name,
            train_category=train.train_category,
            train_type=train.train_type,
            origin_code=train.origin_code or (train.origin_station.code if train.origin_station else ""),
            origin_name=train.origin_station.name if train.origin_station else "",
            destination_code=train.destination_code or (train.destination_station.code if train.destination_station else ""),
            destination_name=train.destination_station.name if train.destination_station else "",
            from_station_code=from_stn.code,
            from_station_name=from_stn.name,
            to_station_code=to_stn.code,
            to_station_name=to_stn.name,
            departure_time=dep_str,
            arrival_time=arr_str,
            duration_hours=dur_h,
            duration_minutes=dur_m,
            duration_formatted=dur_formatted,
            distance_km=sec_dist,
            operating_days=train.operating_days,
            runs_on_day=runs_on_day,
            platform_from=fs.platform_number or "1",
            platform_to=ts.platform_number or "1",
            intermediate_stops_count=len(inter_list),
            intermediate_stops=inter_list,
            live_status=live_info
        ))

    # Sort matched trains chronologically by departure time
    matched_items.sort(key=lambda x: x.departure_time)

    # Prepare station responses
    from_res = {
        "id": from_stn.id,
        "code": from_stn.code,
        "name": from_stn.name,
        "zone_id": from_stn.zone_id,
        "division_id": from_stn.division_id,
        "state": from_stn.state,
        "district": from_stn.district,
        "city": from_stn.city,
        "latitude": from_stn.latitude,
        "longitude": from_stn.longitude,
        "elevation": from_stn.elevation,
        "number_of_platforms": from_stn.number_of_platforms,
        "number_of_tracks": from_stn.number_of_tracks,
        "loop_lines": from_stn.loop_lines,
        "category": from_stn.category,
        "station_type": from_stn.station_type,
        "track_gauge": from_stn.track_gauge,
        "electrification": from_stn.electrification,
        "is_junction": from_stn.is_junction,
        "verified": from_stn.verified,
        "created_at": from_stn.created_at
    }
    to_res = {
        "id": to_stn.id,
        "code": to_stn.code,
        "name": to_stn.name,
        "zone_id": to_stn.zone_id,
        "division_id": to_stn.division_id,
        "state": to_stn.state,
        "district": to_stn.district,
        "city": to_stn.city,
        "latitude": to_stn.latitude,
        "longitude": to_stn.longitude,
        "elevation": to_stn.elevation,
        "number_of_platforms": to_stn.number_of_platforms,
        "number_of_tracks": to_stn.number_of_tracks,
        "loop_lines": to_stn.loop_lines,
        "category": to_stn.category,
        "station_type": to_stn.station_type,
        "track_gauge": to_stn.track_gauge,
        "electrification": to_stn.electrification,
        "is_junction": to_stn.is_junction,
        "verified": to_stn.verified,
        "created_at": to_stn.created_at
    }

    day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    day_str = day_names[calc_day_idx] if calc_day_idx is not None else "All Days"

    return TrainsBetweenStationsResponse(
        from_station=from_res,
        to_station=to_res,
        journey_date=journey_date,
        day_of_week=day_str,
        total_services_found=len(matched_items),
        stopping_services_count=stopping_cnt,
        pass_through_services_count=pass_cnt,
        trains=matched_items,
        data_source="Verified Indian Railways Master Timetable (CRIS/WTT 2026)"
    )

@router.get("/categories")
def get_train_categories(db: Session = Depends(get_db)):
    cats = db.query(TrainCategory).all()
    res = []
    for c in cats:
        cnt = db.query(Train).filter(Train.train_category.ilike(f"%{c.name}%")).count()
        res.append({
            "code": c.code,
            "name": c.name,
            "service_group": c.service_group,
            "description": c.description,
            "trains_count": cnt
        })
    return res

@router.get("/number/{train_number}", response_model=TrainResponse)
def get_train_by_number(train_number: str, db: Session = Depends(get_db)):
    t = db.query(Train).filter(Train.train_number == train_number.strip()).first()
    if not t:
        raise HTTPException(status_code=404, detail=f"Train number '{train_number}' not found")
    return get_train(t.id, db)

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
            "distance_from_prev_km": s.distance_from_prev_km,
            "day_count": s.day_count,
            "platform_number": s.platform_number,
            "is_through_pass": s.is_through_pass,
            "is_technical_halt": s.is_technical_halt,
            "line_identifier": s.line_identifier,
            "station_code": stn.code if stn else None,
            "station_name": stn.name if stn else None
        })

    return {
        "id": t.id,
        "train_number": t.train_number,
        "train_name": t.train_name,
        "train_category": t.train_category,
        "train_type": t.train_type,
        "origin_station_id": t.origin_station_id,
        "destination_station_id": t.destination_station_id,
        "origin_code": orig.code if orig else t.origin_code,
        "origin_name": orig.name if orig else None,
        "destination_code": dest.code if dest else t.destination_code,
        "destination_name": dest.name if dest else None,
        "frequency": t.frequency,
        "operating_days": t.operating_days,
        "scheduled_speed_kmh": t.scheduled_speed_kmh,
        "max_speed_kmh": t.max_speed_kmh,
        "rake_type": t.rake_type,
        "total_distance_km": t.total_distance_km,
        "duration_hours": t.duration_hours,
        "duration_minutes": t.duration_minutes,
        "return_train_number": t.return_train_number,
        "priority": t.priority,
        "is_cancelled": t.is_cancelled,
        "is_diverted": t.is_diverted,
        "source_reference": t.source_reference,
        "created_at": t.created_at,
        "stops": stops_res
    }

@router.post("", response_model=TrainResponse)
def create_train(payload: TrainCreate, db: Session = Depends(get_db)):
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
        train_type=payload.train_type,
        origin_station_id=payload.origin_station_id,
        destination_station_id=payload.destination_station_id,
        origin_code=orig.code,
        destination_code=dest.code,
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
                distance_from_prev_km=st.distance_from_prev_km,
                day_count=st.day_count,
                platform_number=st.platform_number,
                is_through_pass=st.is_through_pass
            )
            db.add(stop_obj)
        db.commit()

    return get_train(train_obj.id, db)
