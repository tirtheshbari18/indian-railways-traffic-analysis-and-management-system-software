from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.database_models import (
    Corridor, CorridorStation, Train, TrainStop, OvertakingEvent, StationYardEvent
)
from app.services.crossing_engine import time_to_minutes, minutes_to_time

class OvertakingEngine:
    """
    Dedicated Railway Overtaking Analysis Engine.
    Detects when a faster train overtakes a slower train moving in the same direction,
    including station loop-line precedences and multi-track running overtakes,
    supporting express trains that skip intermediate stations.
    """

    @staticmethod
    def detect_overtakings_for_corridor(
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

        all_stops = (
            db.query(TrainStop)
            .filter(TrainStop.station_id.in_(station_ids))
            .order_by(TrainStop.train_id, TrainStop.sequence_number)
            .all()
        )

        stops_by_train: Dict[int, List[TrainStop]] = {}
        for stop in all_stops:
            stops_by_train.setdefault(stop.train_id, []).append(stop)

        # Build trajectory segments for each train
        train_trajectories: Dict[int, Dict[str, Any]] = {}

        for train_id, stops in stops_by_train.items():
            valid_stops = [s for s in stops if s.station_id in station_dist]
            if len(valid_stops) < 2:
                continue

            first_dist = station_dist[valid_stops[0].station_id]
            last_dist = station_dist[valid_stops[-1].station_id]
            direction = "DOWN" if last_dist > first_dist else "UP"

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

        overtake_events: List[Dict[str, Any]] = []

        all_train_ids = list(train_trajectories.keys())
        for i in range(len(all_train_ids)):
            for j in range(len(all_train_ids)):
                if i == j:
                    continue
                t1_id = all_train_ids[i] # Potential overtaken train (slower)
                t2_id = all_train_ids[j] # Potential overtaking train (faster)

                t1_data = train_trajectories[t1_id]
                t2_data = train_trajectories[t2_id]

                if t1_data["direction"] != t2_data["direction"]:
                    continue # Must be same direction

                t1 = db.query(Train).filter(Train.id == t1_id).first()
                t2 = db.query(Train).filter(Train.id == t2_id).first()
                if not t1 or not t2:
                    continue

                direction = t1_data["direction"]

                # 1. Station Loop Line Precedence Overtake
                # If t1 halts at station S and t2 passes through or halts briefly during t1 halt
                for s1 in t1_data["stops"]:
                    if s1.halt_duration_minutes >= 8:
                        t1_arr = time_to_minutes(s1.arrival_time or s1.departure_time)
                        t1_dep = time_to_minutes(s1.departure_time or s1.arrival_time)

                        # Find t2 position at station S: either a stop or interpolated through pass
                        s_id = s1.station_id
                        s_dist = station_dist[s_id]

                        # Check if t2 has a stop at s_id
                        s2_match = next((s for s in t2_data["stops"] if s.station_id == s_id), None)
                        if s2_match:
                            t2_arr = time_to_minutes(s2_match.arrival_time or s2_match.departure_time)
                            t2_dep = time_to_minutes(s2_match.departure_time or s2_match.arrival_time)
                            if (t2_arr is not None and t2_dep is not None and
                                t1_arr <= t2_arr and t2_dep < t1_dep):
                                stn = station_obj.get(s_id)
                                loc_str = f"{stn.name} ({stn.code}) - Loop Line Precedence"
                                halt_diff = s1.halt_duration_minutes

                                overtake_events.append({
                                    "corridor_id": corridor_id,
                                    "corridor_name": corridor.name,
                                    "overtaking_train_id": t2.id,
                                    "overtaking_train_number": t2.train_number,
                                    "overtaking_train_name": t2.train_name,
                                    "overtaking_category": t2.train_category,
                                    "overtaken_train_id": t1.id,
                                    "overtaken_train_number": t1.train_number,
                                    "overtaken_train_name": t1.train_name,
                                    "overtaken_category": t1.train_category,
                                    "station_id": s_id,
                                    "section_from_station_id": None,
                                    "section_to_station_id": None,
                                    "location_name": loc_str,
                                    "event_date": date_str,
                                    "scheduled_overtake_time": minutes_to_time(t2_dep),
                                    "actual_overtake_time": None,
                                    "direction": direction,
                                    "scheduled_time_diff_min": t1_dep - t2_dep,
                                    "overtaken_halt_minutes": halt_diff,
                                    "verification_status": "Verified",
                                    "confidence_score": 0.96,
                                    "notes": f"{t2.train_name} gave precedence over {t1.train_name} on Loop Line ({halt_diff}m detention)."
                                })
                                continue

                # 2. Section Trajectory Inversion (t2 overtakes t1 while running between stations)
                # Compare overlapping segments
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

                        # Velocities
                        v1 = abs(seg1["d_to"] - seg1["d_from"]) / (t1_end - t1_start)
                        v2 = abs(seg2["d_to"] - seg2["d_from"]) / (t2_end - t2_start)

                        # Must be faster to overtake
                        if v2 <= v1:
                            continue

                        # Check if t2 departs after t1 (or same time) at overlap start, but arrives before t1 at overlap end
                        # Time at overlap_d_min
                        if direction == "DOWN":
                            t1_at_start = t1_start + (overlap_d_min - seg1["d_from"]) / v1
                            t2_at_start = t2_start + (overlap_d_min - seg2["d_from"]) / v2
                            t1_at_end = t1_start + (overlap_d_max - seg1["d_from"]) / v1
                            t2_at_end = t2_start + (overlap_d_max - seg2["d_from"]) / v2
                        else:
                            t1_at_start = t1_start + (seg1["d_from"] - overlap_d_max) / v1
                            t2_at_start = t2_start + (seg2["d_from"] - overlap_d_max) / v2
                            t1_at_end = t1_start + (seg1["d_from"] - overlap_d_min) / v1
                            t2_at_end = t2_start + (seg2["d_from"] - overlap_d_min) / v2

                        # Inversion condition: t2 was behind at start, but ahead at end
                        if t2_at_start >= t1_at_start and t2_at_end < t1_at_end:
                            # Intersection
                            # seg1["d_from"] + sgn*v1*(t* - t1_start) = seg2["d_from"] + sgn*v2*(t* - t2_start)
                            # (v2 - v1) * t* = v2*t2_start - v1*t1_start + sgn*(seg1["d_from"] - seg2["d_from"])
                            sgn = 1 if direction == "DOWN" else -1
                            t_overtake = (v2 * t2_start - v1 * t1_start + sgn * (seg1["d_from"] - seg2["d_from"])) / (v2 - v1)
                            x_overtake = seg1["d_from"] + sgn * v1 * (t_overtake - t1_start)

                            # Find nearest corridor station
                            nearest_cs = None
                            for idx in range(len(corridor_stations) - 1):
                                cs_a = corridor_stations[idx]
                                cs_b = corridor_stations[idx + 1]
                                if cs_a.distance_from_origin_km <= x_overtake <= cs_b.distance_from_origin_km:
                                    nearest_cs = (cs_a, cs_b)
                                    break

                            if nearest_cs:
                                sec_a, sec_b = nearest_cs
                                loc_name = f"Section: {sec_a.station.code} – {sec_b.station.code} (KM {x_overtake:.1f})"
                                sec_from = sec_a.station_id
                                sec_to = sec_b.station_id
                            else:
                                loc_name = f"Corridor Section (KM {x_overtake:.1f})"
                                sec_from = seg1["from_station_id"]
                                sec_to = seg1["to_station_id"]

                            time_diff = int(round(t1_at_end - t2_at_end))

                            overtake_events.append({
                                "corridor_id": corridor_id,
                                "corridor_name": corridor.name,
                                "overtaking_train_id": t2.id,
                                "overtaking_train_number": t2.train_number,
                                "overtaking_train_name": t2.train_name,
                                "overtaking_category": t2.train_category,
                                "overtaken_train_id": t1.id,
                                "overtaken_train_number": t1.train_number,
                                "overtaken_train_name": t1.train_name,
                                "overtaken_category": t1.train_category,
                                "station_id": None,
                                "section_from_station_id": sec_from,
                                "section_to_station_id": sec_to,
                                "location_name": loc_name,
                                "event_date": date_str,
                                "scheduled_overtake_time": minutes_to_time(int(round(t_overtake))),
                                "actual_overtake_time": None,
                                "direction": direction,
                                "scheduled_time_diff_min": max(1, time_diff),
                                "overtaken_halt_minutes": 0,
                                "verification_status": "Simulated",
                                "confidence_score": 0.90,
                                "notes": f"{t2.train_name} overtakes {t1.train_name} on multi-track section at KM {x_overtake:.1f}."
                            })

        if persist and overtake_events:
            for ev in overtake_events:
                exists = (
                    db.query(OvertakingEvent)
                    .filter(
                        OvertakingEvent.corridor_id == ev["corridor_id"],
                        OvertakingEvent.overtaking_train_id == ev["overtaking_train_id"],
                        OvertakingEvent.overtaken_train_id == ev["overtaken_train_id"],
                        OvertakingEvent.scheduled_overtake_time == ev["scheduled_overtake_time"]
                    )
                    .first()
                )
                if not exists:
                    new_ov = OvertakingEvent(
                        corridor_id=ev["corridor_id"],
                        overtaking_train_id=ev["overtaking_train_id"],
                        overtaken_train_id=ev["overtaken_train_id"],
                        station_id=ev.get("station_id"),
                        section_from_station_id=ev.get("section_from_station_id"),
                        section_to_station_id=ev.get("section_to_station_id"),
                        event_date=ev["event_date"],
                        scheduled_overtake_time=ev["scheduled_overtake_time"],
                        direction=ev["direction"],
                        scheduled_time_diff_min=ev.get("scheduled_time_diff_min", 5),
                        overtaken_halt_minutes=ev.get("overtaken_halt_minutes", 0),
                        verification_status=ev.get("verification_status", "Predicted"),
                        confidence_score=ev.get("confidence_score", 0.9),
                        notes=ev.get("notes")
                    )
                    db.add(new_ov)
            db.commit()

        return overtake_events
