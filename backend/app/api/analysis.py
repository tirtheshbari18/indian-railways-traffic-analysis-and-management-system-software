import pandas as pd
import numpy as np
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.models.database_models import (
    Corridor, CorridorStation, Station, Train, TrainStop,
    CrossingEvent, OvertakingEvent, TrafficRecord
)

router = APIRouter(prefix="/analysis", tags=["Advanced Traffic Analysis"])

@router.get("/corridor-congestion")
def get_corridor_congestion(
    corridor_id: int = Query(...),
    db: Session = Depends(get_db)
):
    corridor = db.query(Corridor).filter(Corridor.id == corridor_id).first()
    if not corridor:
        return {"error": "Corridor not found"}

    cs_list = (
        db.query(CorridorStation)
        .filter(CorridorStation.corridor_id == corridor_id)
        .order_by(CorridorStation.sequence_number)
        .all()
    )

    # Hourly congestion curve from traffic records
    records = (
        db.query(TrafficRecord)
        .filter(TrafficRecord.corridor_id == corridor_id)
        .order_by(TrafficRecord.hour_of_day)
        .all()
    )

    hourly_data = []
    for r in records:
        hourly_data.append({
            "hour": f"{r.hour_of_day:02d}:00",
            "total_trains": r.total_trains,
            "passenger_trains": r.passenger_trains,
            "freight_trains": r.freight_trains,
            "avg_speed": r.average_speed_kmh,
            "congestion_index": r.congestion_index
        })

    # If no records exist for this corridor, generate realistic hourly synthetic curves based on stops
    if not hourly_data:
        for hr in range(24):
            base_count = 3 if (hr < 5 or hr > 22) else (8 if (7 <= hr <= 11 or 16 <= hr <= 20) else 5)
            cong = round(base_count / 10.0, 2)
            hourly_data.append({
                "hour": f"{hr:02d}:00",
                "total_trains": base_count,
                "passenger_trains": int(base_count * 0.7),
                "freight_trains": base_count - int(base_count * 0.7),
                "avg_speed": round(105 - (cong * 30), 1),
                "congestion_index": cong
            })

    # Bottleneck block section analysis
    # Sections with highest crossings + overtakes = highest headway stress
    section_stress = []
    for i in range(len(cs_list) - 1):
        s_a = cs_list[i].station
        s_b = cs_list[i+1].station
        dist = abs(cs_list[i+1].distance_from_origin_km - cs_list[i].distance_from_origin_km)

        crossings = db.query(CrossingEvent).filter(
            CrossingEvent.corridor_id == corridor_id,
            CrossingEvent.section_from_station_id == s_a.id,
            CrossingEvent.section_to_station_id == s_b.id
        ).count()

        overtakes = db.query(OvertakingEvent).filter(
            OvertakingEvent.corridor_id == corridor_id,
            (
                (OvertakingEvent.section_from_station_id == s_a.id) |
                (OvertakingEvent.station_id == s_a.id)
            )
        ).count()

        stress_score = round(min(1.0, (crossings * 0.25 + overtakes * 0.35 + (dist / 50.0) * 0.2)), 2)

        status = "Critical Bottleneck" if stress_score >= 0.7 else ("Moderate Congestion" if stress_score >= 0.4 else "Free Flow")

        section_stress.append({
            "section": f"{s_a.code} – {s_b.code}",
            "from_station": s_a.name,
            "to_station": s_b.name,
            "distance_km": dist,
            "crossings_count": crossings,
            "overtakings_count": overtakes,
            "stress_index": stress_score,
            "status": status
        })

    return {
        "corridor_id": corridor.id,
        "corridor_name": corridor.name,
        "total_distance_km": corridor.total_distance_km,
        "hourly_congestion": hourly_data,
        "section_stress": section_stress
    }

@router.get("/category-comparison")
def get_category_comparison(db: Session = Depends(get_db)):
    trains = db.query(Train).all()
    if not trains:
        return {"categories": []}

    data = []
    for t in trains:
        halts = [s.halt_duration_minutes for s in t.stops if s.halt_duration_minutes > 0]
        avg_halt = float(np.mean(halts)) if halts else 0.0
        data.append({
            "category": t.train_category,
            "scheduled_speed": t.scheduled_speed_kmh,
            "max_speed": t.max_speed_kmh,
            "halt_count": len(halts),
            "avg_halt": avg_halt,
            "priority": t.priority
        })

    df = pd.DataFrame(data)
    grouped = df.groupby("category").agg(
        train_count=("scheduled_speed", "count"),
        avg_scheduled_speed=("scheduled_speed", "mean"),
        avg_max_speed=("max_speed", "mean"),
        avg_halts_per_trip=("halt_count", "mean"),
        avg_halt_duration_mins=("avg_halt", "mean")
    ).reset_index()

    result = []
    for _, row in grouped.iterrows():
        result.append({
            "category": row["category"],
            "train_count": int(row["train_count"]),
            "avg_scheduled_speed": round(float(row["avg_scheduled_speed"]), 1),
            "avg_max_speed": round(float(row["avg_max_speed"]), 1),
            "avg_halts_per_trip": round(float(row["avg_halts_per_trip"]), 1),
            "avg_halt_duration_mins": round(float(row["avg_halt_duration_mins"]), 1)
        })

    return {"categories": result}

@router.get("/station-traffic-ranking")
def get_station_traffic_ranking(
    limit: int = Query(15),
    db: Session = Depends(get_db)
):
    stops = db.query(TrainStop).all()
    if not stops:
        return {"stations": []}

    stn_counts: Dict[int, Dict[str, Any]] = {}
    for st in stops:
        s_id = st.station_id
        if s_id not in stn_counts:
            stn = st.station
            stn_counts[s_id] = {
                "station_id": s_id,
                "station_code": stn.code if stn else "",
                "station_name": stn.name if stn else "",
                "platforms": stn.number_of_platforms if stn else 2,
                "stops_count": 0,
                "through_count": 0,
                "total_trains": 0,
                "total_halt_mins": 0
            }

        stn_counts[s_id]["total_trains"] += 1
        if st.halt_duration_minutes > 0:
            stn_counts[s_id]["stops_count"] += 1
            stn_counts[s_id]["total_halt_mins"] += st.halt_duration_minutes
        else:
            stn_counts[s_id]["through_count"] += 1

    sorted_stns = sorted(stn_counts.values(), key=lambda x: x["total_trains"], reverse=True)
    return {"stations": sorted_stns[:limit]}

@router.get("/weekday-distribution")
def get_weekday_distribution(db: Session = Depends(get_db)):
    trains = db.query(Train).all()
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    day_counts = [0] * 7

    for t in trains:
        op = t.operating_days or "1111111"
        for i in range(min(7, len(op))):
            if op[i] == '1':
                day_counts[i] += 1

    return {
        "days": [
            {"day": days[i], "active_trains": day_counts[i], "index": i}
            for i in range(7)
        ]
    }
