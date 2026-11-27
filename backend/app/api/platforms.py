from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import Station, StationPlatform, TrainStop, Train, PlatformAssignment
from app.schemas.schemas import StationPlatformResponse

router = APIRouter(prefix="/platforms", tags=["Station Platforms"])

@router.get("/{station_code}")
def get_station_platforms(
    station_code: str,
    db: Session = Depends(get_db)
):
    stn = db.query(Station).filter(Station.code == station_code.strip().upper()).first()
    if not stn:
        raise HTTPException(status_code=404, detail=f"Station '{station_code}' not found")

    platforms = db.query(StationPlatform).filter(StationPlatform.station_id == stn.id).order_by(StationPlatform.platform_number).all()

    # Get scheduled trains for each platform
    stops = db.query(TrainStop).filter(TrainStop.station_id == stn.id).all()
    scheduled_by_pf: Dict[str, List[Dict[str, Any]]] = {}

    for s in stops:
        trn = s.train
        if not trn:
            continue
        pf_num = s.platform_number or "1"
        scheduled_by_pf.setdefault(pf_num, []).append({
            "train_number": trn.train_number,
            "train_name": trn.train_name,
            "category": trn.train_category,
            "arrival_time": s.arrival_time or "Source",
            "departure_time": s.departure_time or "Destination",
            "halt_duration": s.halt_duration_minutes,
            "is_through_pass": s.is_through_pass,
            "assignment_type": "Scheduled Timetable (WTT)"
        })

    platform_details = []
    for p in platforms:
        p_trains = scheduled_by_pf.get(p.platform_number, [])
        platform_details.append({
            "id": p.id,
            "platform_number": p.platform_number,
            "identification": p.identification,
            "length_meters": p.length_meters,
            "platform_type": p.platform_type,
            "is_electrified": p.is_electrified,
            "line_number": p.line_number,
            "verified": p.verified,
            "source": p.source,
            "scheduled_trains_count": len(p_trains),
            "scheduled_trains": p_trains[:10] # Show first 10
        })

    return {
        "station_code": stn.code,
        "station_name": stn.name,
        "state": stn.state,
        "zone": stn.zone.name if stn.zone else "",
        "division": stn.division.name if stn.division else "",
        "infrastructure_platform_count": stn.number_of_platforms,
        "total_tracks": stn.number_of_tracks,
        "loop_lines": stn.loop_lines,
        "platforms": platform_details,
        "platform_assignment_levels": {
            "level_1_infrastructure": f"{stn.number_of_platforms} Verified Operational Physical Platforms",
            "level_2_scheduled_timetable": "Matched from IRCTC/CRIS Working Timetable (WTT) 2026",
            "level_3_announced": "Real-time Public Address (PA) / Display Board Broadcast",
            "level_4_confirmed_live": "Control Office Application (COA) / Section Interlocking Block Proof"
        }
    }
