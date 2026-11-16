import io
import csv
from typing import Optional
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database_models import Station, Corridor, CorridorStation, Train, TrainStop, StationYardEvent, DataSource, AuditLog

router = APIRouter(prefix="/imports", tags=["Data Imports"])

@router.get("/sources")
def get_data_sources(db: Session = Depends(get_db)):
    sources = db.query(DataSource).all()
    return [{
        "id": s.id,
        "name": s.name,
        "source_type": s.source_type,
        "description": s.description,
        "reliability_score": s.reliability_score,
        "is_authorized": s.is_authorized
    } for s in sources]

@router.post("/csv")
async def import_csv(
    import_type: str = Form(..., description="stations, corridors, trains, yard_events"),
    data_source_id: Optional[int] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    contents = await file.read()
    try:
        decoded = contents.decode("utf-8")
    except Exception:
        decoded = contents.decode("latin1")

    reader = csv.DictReader(io.StringIO(decoded))
    imported_count = 0
    errors = []

    if import_type == "stations":
        for idx, row in enumerate(reader, start=2):
            try:
                code = row.get("Station Code", row.get("code", "")).strip().upper()
                name = row.get("Station Name", row.get("name", "")).strip()
                if not code or not name:
                    continue

                lat = float(row.get("Latitude", row.get("lat", 0.0)))
                lng = float(row.get("Longitude", row.get("lng", 0.0)))
                pf = int(row.get("Platforms", row.get("number_of_platforms", 2)))

                existing = db.query(Station).filter(Station.code == code).first()
                if existing:
                    existing.name = name
                    existing.latitude = lat
                    existing.longitude = lng
                    existing.number_of_platforms = pf
                else:
                    new_stn = Station(
                        code=code,
                        name=name,
                        latitude=lat,
                        longitude=lng,
                        number_of_platforms=pf,
                        verified=True
                    )
                    db.add(new_stn)
                imported_count += 1
            except Exception as e:
                errors.append(f"Row {idx}: {str(e)}")

        db.commit()

    elif import_type == "yard_events":
        for idx, row in enumerate(reader, start=2):
            try:
                stn_code = row.get("station_code", row.get("Station Code", "")).strip().upper()
                stn = db.query(Station).filter(Station.code == stn_code).first()
                if not stn:
                    continue

                ev_cat = row.get("event_category", row.get("Category", "Platform traffic")).strip()
                track = row.get("track_number", "PF-1").strip()
                arr_t = row.get("entry_time", "08:00").strip()
                dep_t = row.get("exit_time", "08:15").strip()
                dur = int(row.get("duration_minutes", 15))

                y_ev = StationYardEvent(
                    station_id=stn.id,
                    event_category=ev_cat,
                    track_number=track,
                    entry_time=arr_t,
                    exit_time=dep_t,
                    duration_minutes=dur,
                    verification_status="Verified",
                    data_source_id=data_source_id
                )
                db.add(y_ev)
                imported_count += 1
            except Exception as e:
                errors.append(f"Row {idx}: {str(e)}")

        db.commit()

    elif import_type == "trains":
        for idx, row in enumerate(reader, start=2):
            try:
                num = row.get("train_number", row.get("Train Number", "")).strip()
                name = row.get("train_name", row.get("Train Name", "")).strip()
                cat = row.get("train_category", row.get("Category", "Mail/Express")).strip()
                orig_code = row.get("origin_code", "MMCT").strip().upper()
                dest_code = row.get("destination_code", "ADI").strip().upper()

                orig = db.query(Station).filter(Station.code == orig_code).first()
                dest = db.query(Station).filter(Station.code == dest_code).first()
                if not orig or not dest:
                    continue

                existing = db.query(Train).filter(Train.train_number == num).first()
                if not existing:
                    trn = Train(
                        train_number=num,
                        train_name=name,
                        train_category=cat,
                        origin_station_id=orig.id,
                        destination_station_id=dest.id,
                        operating_days=row.get("operating_days", "1111111"),
                        scheduled_speed_kmh=float(row.get("speed", 85.0)),
                        max_speed_kmh=int(row.get("max_speed", 130))
                    )
                    db.add(trn)
                    imported_count += 1
            except Exception as e:
                errors.append(f"Row {idx}: {str(e)}")

        db.commit()

    else:
        raise HTTPException(status_code=400, detail=f"Unsupported import type: {import_type}")

    # Audit log
    audit = AuditLog(
        action=f"IMPORT_{import_type.upper()}",
        entity_type=import_type,
        details=f"Imported {imported_count} records from {file.filename}. Errors: {len(errors)}"
    )
    db.add(audit)
    db.commit()

    return {
        "message": f"Successfully processed {file.filename}",
        "import_type": import_type,
        "records_imported": imported_count,
        "errors": errors[:10]
    }
