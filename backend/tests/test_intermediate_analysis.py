from app.services.intermediate_analyzer import IntermediateAnalyzer
from app.models.database_models import Corridor, Station

def test_intermediate_analysis(db):
    corridor = db.query(Corridor).filter(Corridor.code == "MMCT-ADI").first()
    assert corridor is not None

    stn_mmct = db.query(Station).filter(Station.code == "MMCT").first()
    stn_st = db.query(Station).filter(Station.code == "ST").first()
    assert stn_mmct is not None and stn_st is not None

    analysis = IntermediateAnalyzer.analyze_section(
        db=db,
        corridor_id=corridor.id,
        from_station_id=stn_mmct.id,
        to_station_id=stn_st.id
    )

    assert analysis["corridor_name"] == corridor.name
    assert analysis["from_station_code"] == "MMCT"
    assert analysis["to_station_code"] == "ST"
    assert analysis["total_distance_km"] == 263.0
    assert analysis["intermediate_stations_count"] >= 7
    assert len(analysis["intermediate_stations"]) == analysis["intermediate_stations_count"]

    # Verify inter-station distance calculation
    for st in analysis["intermediate_stations"]:
        assert "station_code" in st
        assert "distance_from_origin" in st
        assert "distance_from_previous" in st
        assert "trains_stopping_count" in st
        assert "trains_passing_count" in st
