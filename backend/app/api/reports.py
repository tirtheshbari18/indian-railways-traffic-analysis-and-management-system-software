from fastapi import APIRouter, Depends, Query, HTTPException, Response
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import CrossingEvent, OvertakingEvent, Corridor
from app.services.report_generator import ReportGenerator
from app.services.intermediate_analyzer import IntermediateAnalyzer

router = APIRouter(prefix="/reports", tags=["Reports & Export"])

@router.get("/crossings/csv")
def download_crossings_csv(corridor_id: int = Query(...), db: Session = Depends(get_db)):
    events = (
        db.query(CrossingEvent)
        .filter(CrossingEvent.corridor_id == corridor_id)
        .order_by(CrossingEvent.scheduled_crossing_time)
        .all()
    )

    ev_list = []
    for e in events:
        loc = e.station.name if e.station else f"{e.section_from.code}–{e.section_to.code}" if (e.section_from and e.section_to) else "Section"
        ev_list.append({
            "id": e.id,
            "corridor_name": e.corridor.name if e.corridor else "Corridor",
            "train1_number": e.train1.train_number if e.train1 else "T1",
            "train1_name": e.train1.train_name if e.train1 else "",
            "train1_direction": e.train1_direction,
            "train2_number": e.train2.train_number if e.train2 else "T2",
            "train2_name": e.train2.train_name if e.train2 else "",
            "train2_direction": e.train2_direction,
            "location_name": loc,
            "scheduled_crossing_time": e.scheduled_crossing_time,
            "verification_status": e.verification_status,
            "confidence_score": e.confidence_score,
            "notes": e.notes or ""
        })

    csv_data = ReportGenerator.generate_csv_crossings(ev_list)
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=crossing_analysis_{corridor_id}.csv"}
    )

@router.get("/crossings/pdf")
def download_crossings_pdf(corridor_id: int = Query(...), db: Session = Depends(get_db)):
    c = db.query(Corridor).filter(Corridor.id == corridor_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Corridor not found")

    events = (
        db.query(CrossingEvent)
        .filter(CrossingEvent.corridor_id == corridor_id)
        .order_by(CrossingEvent.scheduled_crossing_time)
        .all()
    )

    headers = ["ID", "T1 (DOWN)", "T2 (UP)", "Crossing Location", "Sched Time", "Status", "Confidence"]
    rows = []
    for e in events:
        loc = e.station.code if e.station else f"{e.section_from.code}–{e.section_to.code}" if (e.section_from and e.section_to) else "Section"
        t1_str = f"{e.train1.train_number} ({e.train1.train_category})" if e.train1 else "T1"
        t2_str = f"{e.train2.train_number} ({e.train2.train_category})" if e.train2 else "T2"
        conf_str = f"{int(e.confidence_score * 100)}%"
        rows.append([
            str(e.id),
            t1_str,
            t2_str,
            loc,
            e.scheduled_crossing_time,
            e.verification_status,
            conf_str
        ])

    pdf_bytes = ReportGenerator.generate_pdf_report(
        title=f"Train Crossing Operations Analysis: {c.name}",
        subtitle=f"Corridor: {c.code} ({c.total_distance_km} km) | Schedule Date: 2026-11-16",
        headers=headers,
        data_rows=rows,
        summary_stats={
            "Total Crossings": len(events),
            "Verified Events": len([e for e in events if e.verification_status == "Verified"]),
            "Simulated Events": len([e for e in events if e.verification_status == "Simulated"])
        }
    )

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=crossing_report_{c.code}.pdf"}
    )

@router.get("/overtakings/csv")
def download_overtakings_csv(corridor_id: int = Query(...), db: Session = Depends(get_db)):
    events = (
        db.query(OvertakingEvent)
        .filter(OvertakingEvent.corridor_id == corridor_id)
        .order_by(OvertakingEvent.scheduled_overtake_time)
        .all()
    )

    ev_list = []
    for e in events:
        loc = e.station.name if e.station else f"{e.section_from.code}–{e.section_to.code}" if (e.section_from and e.section_to) else "Section"
        ev_list.append({
            "id": e.id,
            "corridor_name": e.corridor.name if e.corridor else "",
            "overtaking_train_number": e.overtaking_train.train_number if e.overtaking_train else "",
            "overtaking_train_name": e.overtaking_train.train_name if e.overtaking_train else "",
            "overtaking_category": e.overtaking_train.train_category if e.overtaking_train else "",
            "overtaken_train_number": e.overtaken_train.train_number if e.overtaken_train else "",
            "overtaken_train_name": e.overtaken_train.train_name if e.overtaken_train else "",
            "overtaken_category": e.overtaken_train.train_category if e.overtaken_train else "",
            "location_name": loc,
            "scheduled_overtake_time": e.scheduled_overtake_time,
            "overtaken_halt_minutes": e.overtaken_halt_minutes,
            "scheduled_time_diff_min": e.scheduled_time_diff_min,
            "verification_status": e.verification_status,
            "confidence_score": e.confidence_score
        })

    csv_data = ReportGenerator.generate_csv_overtakings(ev_list)
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=overtaking_analysis_{corridor_id}.csv"}
    )

@router.get("/overtakings/pdf")
def download_overtakings_pdf(corridor_id: int = Query(...), db: Session = Depends(get_db)):
    c = db.query(Corridor).filter(Corridor.id == corridor_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Corridor not found")

    events = (
        db.query(OvertakingEvent)
        .filter(OvertakingEvent.corridor_id == corridor_id)
        .order_by(OvertakingEvent.scheduled_overtake_time)
        .all()
    )

    headers = ["ID", "Overtaking Train", "Overtaken Train", "Location", "Time", "Detention", "Status"]
    rows = []
    for e in events:
        loc = e.station.code if e.station else f"{e.section_from.code}–{e.section_to.code}" if (e.section_from and e.section_to) else "Section"
        t1_str = f"{e.overtaking_train.train_number} ({e.overtaking_train.train_category})" if e.overtaking_train else "Overtaking"
        t2_str = f"{e.overtaken_train.train_number} ({e.overtaken_train.train_category})" if e.overtaken_train else "Overtaken"
        det_str = f"{e.overtaken_halt_minutes} mins"
        rows.append([
            str(e.id),
            t1_str,
            t2_str,
            loc,
            e.scheduled_overtake_time,
            det_str,
            e.verification_status
        ])

    pdf_bytes = ReportGenerator.generate_pdf_report(
        title=f"Train Overtaking & Precedence Report: {c.name}",
        subtitle=f"Corridor: {c.code} ({c.total_distance_km} km) | Schedule Date: 2026-11-16",
        headers=headers,
        data_rows=rows,
        summary_stats={
            "Total Overtakes": len(events),
            "Loop Line Precedences": len([e for e in events if e.station_id is not None]),
            "Mid-Section Inversions": len([e for e in events if e.station_id is None])
        }
    )

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=overtaking_report_{c.code}.pdf"}
    )
