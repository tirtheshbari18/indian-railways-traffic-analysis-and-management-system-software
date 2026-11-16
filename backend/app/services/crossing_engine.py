from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.database_models import (
    Corridor, CorridorStation, Train, TrainStop, CrossingEvent
)

def time_to_minutes(time_str: Optional[str]) -> Optional[int]:
    if not time_str:
        return None
    try:
        parts = time_str.strip().split(":")
        return int(parts[0]) * 60 + int(parts[1])
    except Exception:
        return None

def minutes_to_time(minutes: int) -> str:
    minutes = int(minutes) % (24 * 60)
    hrs = minutes // 60
    mins = minutes % 60
    return f"{hrs:02d}:{mins:02d}"

class CrossingEngine:
    """
    Dedicated Railway Crossing Analysis Engine.
    Identifies crossing events when two trains travel in opposite directions
    (UP vs DOWN) along a shared railway corridor, handling both all-stop and express trains.
    """

    @staticmethod
    def detect_crossings_for_corridor(
        db: Session,
        corridor_id: int,
        date_str: str = "2026-11-16",
        persist: bool = False
    ) -> List[Dict[str, Any]]:
        corridor = db.query(Corridor).filter(Corridor.id == corridor_id).first()
        if not corridor:
            return []

        corridor_stations = (
            db.query(CorridorStation)
            .filter(CorridorStation.corridor_id == corridor_id)
            .order_by(CorridorStation.sequence_number)
            .all()
        )
        if len(corridor_stations) < 2:
            return []

        station_dist = {cs.station_id: cs.distance_from_origin_km for cs in corridor_stations}
        station_obj = {cs.station_id: cs.station for cs in corridor_stations}
        station_ids = list(station_dist.keys())

        # Fetch stops for corridor stations
        all_stops = (
            db.query(TrainStop)
            .filter(TrainStop.station_id.in_(station_ids))
            .order_by(TrainStop.train_id, TrainStop.sequence_number)
            .all()
        )

        stops_by_train: Dict[int, List[TrainStop]] = {}
        for stop in all_stops:
            stops_by_train.setdefault(stop.train_id, []).append(stop)

        # Categorize trains into DOWN (distance increasing) and UP (distance decreasing)
        train_trajectories: Dict[int, Dict[str, Any]] = {}

        for train_id, stops in stops_by_train.items():
            valid_stops = [s for s in stops if s.station_id in station_dist]
            if len(valid_stops) < 2:
                continue

            first_dist = station_dist[valid_stops[0].station_id]
            last_dist = station_dist[valid_stops[-1].station_id]
            direction = "DOWN" if last_dist > first_dist else "UP"

            # Build segments between consecutive stops for this train
            segments = []
            for k in range(len(valid_stops) - 1):
                s1 = valid_stops[k]
                s2 = valid_stops[k + 1]

                d1 = station_dist[s1.station_id]
                d2 = station_dist[s2.station_id]

                t1_dep = time_to_minutes(s1.departure_time or s1.arrival_time)
                t2_arr = time_to_minutes(s2.arrival_time or s2.departure_time)

                if t1_dep is not None and t2_arr is not None and t2_arr > t1_dep:
                    segments.append({
                        "from_station_id": s1.station_id,
                        "to_station_id": s2.station_id,
                        "d_from": d1,
                        "d_to": d2,
                        "t_dep": t1_dep,
                        "t_arr": t2_arr,
                        "s1_stop": s1,
                        "s2_stop": s2
                    })

            train_trajectories[train_id] = {
                "direction": direction,
                "stops": valid_stops,
                "segments": segments
            }

        detected_events: List[Dict[str, Any]] = []

        # Compare every DOWN train with every UP train
        down_train_ids = [t_id for t_id, data in train_trajectories.items() if data["direction"] == "DOWN"]
        up_train_ids = [t_id for t_id, data in train_trajectories.items() if data["direction"] == "UP"]

        for t1_id in down_train_ids:
            t1 = db.query(Train).filter(Train.id == t1_id).first()
            if not t1:
                continue
            t1_data = train_trajectories[t1_id]

            for t2_id in up_train_ids:
                t2 = db.query(Train).filter(Train.id == t2_id).first()
                if not t2:
                    continue
                t2_data = train_trajectories[t2_id]

                # Check station overlap (both trains halted at same station simultaneously)
                for s1 in t1_data["stops"]:
                    for s2 in t2_data["stops"]:
                        if s1.station_id == s2.station_id:
                            arr1 = time_to_minutes(s1.arrival_time or s1.departure_time)
                            dep1 = time_to_minutes(s1.departure_time or s1.arrival_time)
                            arr2 = time_to_minutes(s2.arrival_time or s2.departure_time)
                            dep2 = time_to_minutes(s2.departure_time or s2.arrival_time)

                            if arr1 is not None and dep1 is not None and arr2 is not None and dep2 is not None:
                                overlap_start = max(arr1, arr2)
                                overlap_end = min(dep1, dep2)
                                if overlap_start <= overlap_end:
                                    cross_m = (overlap_start + overlap_end) // 2
                                    stn = station_obj.get(s1.station_id)
                                    stn_name = f"{stn.name} ({stn.code})" if stn else f"Station {s1.station_id}"
                                    detected_events.append({
                                        "corridor_id": corridor_id,
                                        "corridor_name": corridor.name,
                                        "train1_id": t1.id,
                                        "train1_number": t1.train_number,
                                        "train1_name": t1.train_name,
                                        "train1_category": t1.train_category,
                                        "train1_direction": "DOWN",
                                        "train2_id": t2.id,
                                        "train2_number": t2.train_number,
                                        "train2_name": t2.train_name,
                                        "train2_category": t2.train_category,
                                        "train2_direction": "UP",
                                        "station_id": s1.station_id,
                                        "section_from_station_id": None,
                                        "section_to_station_id": None,
                                        "location_name": f"{stn_name} - Station Crossing",
                                        "event_date": date_str,
                                        "scheduled_crossing_time": minutes_to_time(cross_m),
                                        "actual_crossing_time": None,
                                        "train1_scheduled_arr": s1.arrival_time,
                                        "train1_scheduled_dep": s1.departure_time,
                                        "train2_scheduled_arr": s2.arrival_time,
                                        "train2_scheduled_dep": s2.departure_time,
                                        "verification_status": "Verified" if (s1.halt_duration_minutes > 0 and s2.halt_duration_minutes > 0) else "Predicted",
                                        "confidence_score": 0.98 if s1.halt_duration_minutes > 0 else 0.92,
                                        "notes": f"Simultaneous presence at {stn.code if stn else ''} with scheduled platform/loop dwell."
                                    })

                # Check segment crossings
                for seg1 in t1_data["segments"]:
                    d1_start = min(seg1["d_from"], seg1["d_to"])
                    d1_end = max(seg1["d_from"], seg1["d_to"])
                    t1_start = seg1["t_dep"]
                    t1_end = seg1["t_arr"]

                    for seg2 in t2_data["segments"]:
                        d2_start = min(seg2["d_from"], seg2["d_to"])
                        d2_end = max(seg2["d_from"], seg2["d_to"])
                        t2_start = seg2["t_dep"]
                        t2_end = seg2["t_arr"]

                        # Spatial overlap
                        overlap_d_min = max(d1_start, d2_start)
                        overlap_d_max = min(d1_end, d2_end)
                        if overlap_d_min >= overlap_d_max:
                            continue

                        # Time overlap
                        overlap_t_min = max(t1_start, t2_start)
                        overlap_t_max = min(t1_end, t2_end)
                        if overlap_t_min > overlap_t_max:
                            continue

                        # Velocities in km/min
                        v1 = (seg1["d_to"] - seg1["d_from"]) / (t1_end - t1_start) # positive
                        v2 = abs(seg2["d_to"] - seg2["d_from"]) / (t2_end - t2_start) # positive speed in UP direction

                        # seg1: x1(t) = seg1["d_from"] + v1 * (t - t1_start)
                        # seg2: x2(t) = seg2["d_from"] - v2 * (t - t2_start)
                        # x1(t*) = x2(t*)
                        # seg1["d_from"] + v1*(t* - t1_start) = seg2["d_from"] - v2*(t* - t2_start)
                        # (v1 + v2) * t* = seg2["d_from"] - seg1["d_from"] + v1*t1_start + v2*t2_start
                        denom = v1 + v2
                        if denom <= 0:
                            continue

                        t_cross = (seg2["d_from"] - seg1["d_from"] + v1 * t1_start + v2 * t2_start) / denom

                        if overlap_t_min <= t_cross <= overlap_t_max:
                            x_cross = seg1["d_from"] + v1 * (t_cross - t1_start)
                            t_cross_m = int(round(t_cross))

                            # Find nearest corridor station or section
                            nearest_cs = None
                            for idx in range(len(corridor_stations) - 1):
                                cs_a = corridor_stations[idx]
                                cs_b = corridor_stations[idx + 1]
                                if cs_a.distance_from_origin_km <= x_cross <= cs_b.distance_from_origin_km:
                                    nearest_cs = (cs_a, cs_b)
                                    break

                            if nearest_cs:
                                sec_a, sec_b = nearest_cs
                                loc_name = f"Between {sec_a.station.code} & {sec_b.station.code} (KM {x_cross:.1f})"
                                sec_from = sec_a.station_id
                                sec_to = sec_b.station_id
                            else:
                                loc_name = f"Corridor Section (KM {x_cross:.1f})"
                                sec_from = seg1["from_station_id"]
                                sec_to = seg1["to_station_id"]

                            detected_events.append({
                                "corridor_id": corridor_id,
                                "corridor_name": corridor.name,
                                "train1_id": t1.id,
                                "train1_number": t1.train_number,
                                "train1_name": t1.train_name,
                                "train1_category": t1.train_category,
                                "train1_direction": "DOWN",
                                "train2_id": t2.id,
                                "train2_number": t2.train_number,
                                "train2_name": t2.train_name,
                                "train2_category": t2.train_category,
                                "train2_direction": "UP",
                                "station_id": None,
                                "section_from_station_id": sec_from,
                                "section_to_station_id": sec_to,
                                "location_name": loc_name,
                                "event_date": date_str,
                                "scheduled_crossing_time": minutes_to_time(t_cross_m),
                                "actual_crossing_time": None,
                                "train1_scheduled_arr": seg1["s2_stop"].arrival_time,
                                "train1_scheduled_dep": seg1["s1_stop"].departure_time,
                                "train2_scheduled_arr": seg2["s2_stop"].arrival_time,
                                "train2_scheduled_dep": seg2["s1_stop"].departure_time,
                                "verification_status": "Simulated",
                                "confidence_score": 0.88,
                                "notes": f"Trajectory intersection at KM {x_cross:.1f} on {loc_name}."
                            })

        if persist and detected_events:
            for ev in detected_events:
                exists = (
                    db.query(CrossingEvent)
                    .filter(
                        CrossingEvent.corridor_id == ev["corridor_id"],
                        CrossingEvent.train1_id == ev["train1_id"],
                        CrossingEvent.train2_id == ev["train2_id"],
                        CrossingEvent.scheduled_crossing_time == ev["scheduled_crossing_time"]
                    )
                    .first()
                )
                if not exists:
                    new_ev = CrossingEvent(
                        corridor_id=ev["corridor_id"],
                        train1_id=ev["train1_id"],
                        train2_id=ev["train2_id"],
                        station_id=ev.get("station_id"),
                        section_from_station_id=ev.get("section_from_station_id"),
                        section_to_station_id=ev.get("section_to_station_id"),
                        event_date=ev["event_date"],
                        scheduled_crossing_time=ev["scheduled_crossing_time"],
                        train1_direction=ev["train1_direction"],
                        train2_direction=ev["train2_direction"],
                        train1_scheduled_arr=ev.get("train1_scheduled_arr"),
                        train1_scheduled_dep=ev.get("train1_scheduled_dep"),
                        train2_scheduled_arr=ev.get("train2_scheduled_arr"),
                        train2_scheduled_dep=ev.get("train2_scheduled_dep"),
                        verification_status=ev.get("verification_status", "Predicted"),
                        confidence_score=ev.get("confidence_score", 0.9),
                        notes=ev.get("notes")
                    )
                    db.add(new_ev)
            db.commit()

        return detected_events
