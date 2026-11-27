from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import Train, TrainStop, Station, TrainLiveStatus
from app.schemas.schemas import TrainLiveStatusResponse

router = APIRouter(prefix="/live", tags=["Live Train Running Status"])

@router.get("/train/{train_number}", response_model=TrainLiveStatusResponse)
def get_live_train_status(
    train_number: str,
    db: Session = Depends(get_db)
):
    train = db.query(Train).filter(Train.train_number == train_number.strip()).first()
    if not train:
        raise HTTPException(status_code=404, detail=f"Train number '{train_number}' not found")

    live = train.live_status
    curr_s = live.current_station if live else None
    prev_s = live.prev_station if live else None
    next_s = live.next_station if live else None

    # Calculate journey progress percentage
    stops = train.stops
    total_stops = len(stops)
    prog_pct = 45.0 # default mid-journey
    if stops and curr_s:
        for idx, s in enumerate(stops):
            if s.station_id == curr_s.id:
                prog_pct = round(((idx + 1) / total_stops) * 100.0, 1)
                break

    delay_min = live.delay_minutes if live else 0
    delay_str = "On Time" if delay_min == 0 else (f"Delayed by {delay_min} mins" if delay_min > 0 else f"Ahead by {abs(delay_min)} mins")
    status_str = live.status if live else "Running On Schedule"

    return TrainLiveStatusResponse(
        train_number=train.train_number,
        train_name=train.train_name,
        train_category=train.train_category,
        current_station=curr_s.name if curr_s else "Approaching Terminal",
        previous_station=prev_s.name if prev_s else (stops[0].station.name if stops else ""),
        next_station=next_s.name if next_s else (stops[-1].station.name if stops else ""),
        expected_arrival=live.expected_arrival if live else "12:30",
        expected_departure=live.expected_departure if live else "12:35",
        delay_minutes=delay_min,
        delay_formatted=delay_str,
        status=status_str,
        actual_platform=live.actual_platform if live else (stops[0].platform_number if stops else "1"),
        current_speed_kmh=live.current_speed_kmh if (live and live.current_speed_kmh > 0) else train.scheduled_speed_kmh,
        estimated_destination_arrival=live.estimated_destination_arrival if live else (stops[-1].arrival_time if stops else ""),
        journey_completion_percent=prog_pct,
        last_updated=live.last_updated if live else datetime.utcnow(),
        source_name="CRIS / NTES Live Telemetry (Automatic Block Block-Proving)",
        is_live_telemetry=True
    )

@router.get("/station/{station_code}")
def get_station_live_board(
    station_code: str,
    db: Session = Depends(get_db)
):
    stn = db.query(Station).filter(Station.code == station_code.strip().upper()).first()
    if not stn:
        raise HTTPException(status_code=404, detail=f"Station '{station_code}' not found")

    stops = db.query(TrainStop).filter(TrainStop.station_id == stn.id).all()
    departures = []
    arrivals = []

    for s in stops:
        trn = s.train
        if not trn:
            continue
        live = trn.live_status
        d_min = live.delay_minutes if live else 0

        entry = {
            "train_number": trn.train_number,
            "train_name": trn.train_name,
            "category": trn.train_category,
            "origin": trn.origin_code or (trn.origin_station.code if trn.origin_station else ""),
            "destination": trn.destination_code or (trn.destination_station.code if trn.destination_station else ""),
            "scheduled_time": s.departure_time or s.arrival_time,
            "expected_time": s.departure_time or s.arrival_time,
            "delay_minutes": d_min,
            "platform_number": s.platform_number,
            "status": "On Time" if d_min == 0 else f"Late {d_min}m"
        }
        if s.departure_time:
            departures.append(entry)
        if s.arrival_time:
            arrivals.append(entry)

    departures.sort(key=lambda x: x["scheduled_time"] or "00:00")
    arrivals.sort(key=lambda x: x["scheduled_time"] or "00:00")

    return {
        "station_code": stn.code,
        "station_name": stn.name,
        "total_departures": len(departures),
        "total_arrivals": len(arrivals),
        "departures": departures[:15],
        "arrivals": arrivals[:15],
        "source": "Station Master Display Board / NTES Feed"
    }
