from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.database_models import (
    Corridor, CorridorStation, Station, Train, TrainStop,
    CrossingEvent, OvertakingEvent, StationYardEvent
)

class IntermediateAnalyzer:
    """
    Dedicated analyzer for section query between any two stations on a corridor.
    Calculates intermediate sequence, inter-station distances, stopping/through trains,
    section crossing events, overtaking events, and yard traffic records.
    """

    @staticmethod
    def analyze_section(
        db: Session,
        corridor_id: int,
        from_station_id: int,
        to_station_id: int
    ) -> Dict[str, Any]:
        corridor = db.query(Corridor).filter(Corridor.id == corridor_id).first()
        if not corridor:
            raise ValueError(f"Corridor ID {corridor_id} not found")

        cs_list = (
            db.query(CorridorStation)
            .filter(CorridorStation.corridor_id == corridor_id)
            .order_by(CorridorStation.sequence_number)
            .all()
        )

        stn_map = {cs.station_id: cs for cs in cs_list}
        if from_station_id not in stn_map or to_station_id not in stn_map:
            raise ValueError("Selected stations must belong to the specified corridor")

        from_cs = stn_map[from_station_id]
        to_cs = stn_map[to_station_id]

        is_reversed = from_cs.sequence_number > to_cs.sequence_number
        if is_reversed:
            seq_start = to_cs.sequence_number
            seq_end = from_cs.sequence_number
            sub_corridor_stations = [
                cs for cs in reversed(cs_list)
                if seq_start <= cs.sequence_number <= seq_end
            ]
        else:
            seq_start = from_cs.sequence_number
            seq_end = to_cs.sequence_number
            sub_corridor_stations = [
                cs for cs in cs_list
                if seq_start <= cs.sequence_number <= seq_end
            ]

        sub_station_ids = [cs.station_id for cs in sub_corridor_stations]
        total_section_distance = abs(to_cs.distance_from_origin_km - from_cs.distance_from_origin_km)

        # Retrieve all train stops in this sub-section
        stops = (
            db.query(TrainStop)
            .filter(TrainStop.station_id.in_(sub_station_ids))
            .all()
        )

        # Group stops by station_id and by train_id
        stops_by_station: Dict[int, List[TrainStop]] = {}
        for s in stops:
            stops_by_station.setdefault(s.station_id, []).append(s)

        # Retrieve yard events for these stations
        yard_events = (
            db.query(StationYardEvent)
            .filter(StationYardEvent.station_id.in_(sub_station_ids))
            .all()
        )
        yard_by_station: Dict[int, List[StationYardEvent]] = {}
        for y in yard_events:
            yard_by_station.setdefault(y.station_id, []).append(y)

        # Retrieve crossing events in this sub-section
        crossing_events = (
            db.query(CrossingEvent)
            .filter(
                CrossingEvent.corridor_id == corridor_id,
                (
                    CrossingEvent.station_id.in_(sub_station_ids) |
                    CrossingEvent.section_from_station_id.in_(sub_station_ids) |
                    CrossingEvent.section_to_station_id.in_(sub_station_ids)
                )
            )
            .all()
        )

        # Retrieve overtaking events in this sub-section
        overtaking_events = (
            db.query(OvertakingEvent)
            .filter(
                OvertakingEvent.corridor_id == corridor_id,
                (
                    OvertakingEvent.station_id.in_(sub_station_ids) |
                    OvertakingEvent.section_from_station_id.in_(sub_station_ids) |
                    OvertakingEvent.section_to_station_id.in_(sub_station_ids)
                )
            )
            .all()
        )

        # Build intermediate station details
        intermediate_stations_data = []
        prev_dist = sub_corridor_stations[0].distance_from_origin_km

        for idx, cs in enumerate(sub_corridor_stations):
            stn = cs.station
            stn_stops = stops_by_station.get(cs.station_id, [])

            stopping_trains = []
            passing_trains = []

            for st in stn_stops:
                train_info = {
                    "train_id": st.train.id,
                    "train_number": st.train.train_number,
                    "train_name": st.train.train_name,
                    "train_category": st.train.train_category,
                    "arrival_time": st.arrival_time or "--:--",
                    "departure_time": st.departure_time or "--:--",
                    "halt_duration_minutes": st.halt_duration_minutes,
                    "platform": st.platform_number,
                    "is_through_pass": st.is_through_pass or (st.halt_duration_minutes == 0 and bool(st.arrival_time))
                }
                if st.halt_duration_minutes > 0:
                    stopping_trains.append(train_info)
                else:
                    passing_trains.append(train_info)

            inter_dist = abs(cs.distance_from_origin_km - prev_dist)
            prev_dist = cs.distance_from_origin_km

            station_crossings = [
                c for c in crossing_events
                if c.station_id == cs.station_id or c.section_from_station_id == cs.station_id
            ]
            station_overtakes = [
                o for o in overtaking_events
                if o.station_id == cs.station_id or o.section_from_station_id == cs.station_id
            ]

            intermediate_stations_data.append({
                "sequence": idx + 1,
                "station_id": stn.id,
                "station_code": stn.code,
                "station_name": stn.name,
                "distance_from_origin": round(abs(cs.distance_from_origin_km - from_cs.distance_from_origin_km), 2),
                "distance_from_previous": round(inter_dist, 2) if idx > 0 else 0.0,
                "platforms": stn.number_of_platforms,
                "loop_lines": stn.loop_lines,
                "trains_stopping_count": len(stopping_trains),
                "trains_passing_count": len(passing_trains),
                "stopping_trains": stopping_trains,
                "passing_trains": passing_trains,
                "yard_records_count": len(yard_by_station.get(cs.station_id, [])),
                "crossing_count": len(station_crossings),
                "overtaking_count": len(station_overtakes)
            })

        # Format crossing events response
        formatted_crossings = []
        for c in crossing_events:
            loc = c.station.name if c.station else f"{c.section_from.code}–{c.section_to.code}" if (c.section_from and c.section_to) else "Section"
            formatted_crossings.append({
                "id": c.id,
                "corridor_id": c.corridor_id,
                "train1_id": c.train1_id,
                "train1_number": c.train1.train_number if c.train1 else "N/A",
                "train1_name": c.train1.train_name if c.train1 else "N/A",
                "train1_category": c.train1.train_category if c.train1 else "N/A",
                "train1_direction": c.train1_direction,
                "train2_id": c.train2_id,
                "train2_number": c.train2.train_number if c.train2 else "N/A",
                "train2_name": c.train2.train_name if c.train2 else "N/A",
                "train2_category": c.train2.train_category if c.train2 else "N/A",
                "train2_direction": c.train2_direction,
                "station_id": c.station_id,
                "section_from_station_id": c.section_from_station_id,
                "section_to_station_id": c.section_to_station_id,
                "location_name": loc,
                "event_date": c.event_date,
                "scheduled_crossing_time": c.scheduled_crossing_time,
                "actual_crossing_time": c.actual_crossing_time,
                "train1_scheduled_arr": c.train1_scheduled_arr,
                "train1_scheduled_dep": c.train1_scheduled_dep,
                "train2_scheduled_arr": c.train2_scheduled_arr,
                "train2_scheduled_dep": c.train2_scheduled_dep,
                "verification_status": c.verification_status,
                "confidence_score": c.confidence_score,
                "notes": c.notes
            })

        # Format overtaking events response
        formatted_overtakes = []
        for o in overtaking_events:
            loc = o.station.name if o.station else f"{o.section_from.code}–{o.section_to.code}" if (o.section_from and o.section_to) else "Section"
            formatted_overtakes.append({
                "id": o.id,
                "corridor_id": o.corridor_id,
                "overtaking_train_id": o.overtaking_train_id,
                "overtaking_train_number": o.overtaking_train.train_number if o.overtaking_train else "N/A",
                "overtaking_train_name": o.overtaking_train.train_name if o.overtaking_train else "N/A",
                "overtaking_category": o.overtaking_train.train_category if o.overtaking_train else "N/A",
                "overtaken_train_id": o.overtaken_train_id,
                "overtaken_train_number": o.overtaken_train.train_number if o.overtaken_train else "N/A",
                "overtaken_train_name": o.overtaken_train.train_name if o.overtaken_train else "N/A",
                "overtaken_category": o.overtaken_train.train_category if o.overtaken_train else "N/A",
                "station_id": o.station_id,
                "section_from_station_id": o.section_from_station_id,
                "section_to_station_id": o.section_to_station_id,
                "location_name": loc,
                "event_date": o.event_date,
                "scheduled_overtake_time": o.scheduled_overtake_time,
                "actual_overtake_time": o.actual_overtake_time,
                "direction": o.direction,
                "scheduled_time_diff_min": o.scheduled_time_diff_min,
                "overtaken_halt_minutes": o.overtaken_halt_minutes,
                "verification_status": o.verification_status,
                "confidence_score": o.confidence_score,
                "notes": o.notes
            })

        # Format yard events response
        formatted_yard = []
        for y in yard_events:
            formatted_yard.append({
                "id": y.id,
                "station_id": y.station_id,
                "station_code": y.station.code if y.station else "N/A",
                "station_name": y.station.name if y.station else "N/A",
                "train_id": y.train_id,
                "train_number": y.train.train_number if y.train else None,
                "train_name": y.train.train_name if y.train else None,
                "event_category": y.event_category,
                "track_number": y.track_number,
                "entry_time": y.entry_time,
                "exit_time": y.exit_time,
                "duration_minutes": y.duration_minutes,
                "event_date": y.event_date,
                "shunting_details": y.shunting_details,
                "status": y.status,
                "verification_status": y.verification_status
            })

        unique_trains_in_section = set(s.train_id for s in stops)

        from_stn = from_cs.station
        to_stn = to_cs.station

        return {
            "corridor_id": corridor_id,
            "corridor_name": corridor.name,
            "from_station_code": from_stn.code,
            "from_station_name": from_stn.name,
            "to_station_code": to_stn.code,
            "to_station_name": to_stn.name,
            "total_distance_km": round(total_section_distance, 2),
            "intermediate_stations_count": len(intermediate_stations_data),
            "intermediate_stations": intermediate_stations_data,
            "total_trains_through_section": len(unique_trains_in_section),
            "crossing_events_in_section": formatted_crossings,
            "overtaking_events_in_section": formatted_overtakes,
            "yard_events_in_section": formatted_yard
        }
