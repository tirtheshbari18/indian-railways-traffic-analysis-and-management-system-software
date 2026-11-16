def test_dashboard_stats(client):
    response = client.get("/api/v1/dashboard/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["total_trains_registered"] >= 10
    assert data["total_railway_stations"] >= 20
    assert data["total_railway_corridors"] >= 5
    assert data["crossing_events_count"] > 0
    assert data["overtaking_events_count"] > 0
    assert "Verified" in data["data_verification_summary"]

def test_corridors_api(client):
    response = client.get("/api/v1/corridors")
    assert response.status_code == 200
    corridors = response.json()
    assert len(corridors) >= 5
    codes = [c["code"] for c in corridors]
    assert "MMCT-ADI" in codes
    assert "CSMT-PUNE" in codes
    assert "BSL-NK" in codes

def test_stations_api(client):
    response = client.get("/api/v1/stations")
    assert response.status_code == 200
    stations = response.json()
    assert len(stations) >= 20
    stn_codes = [s["code"] for s in stations]
    assert "MMCT" in stn_codes
    assert "CSMT" in stn_codes
    assert "ADI" in stn_codes

def test_trains_api_and_duplicate_prevention(client):
    response = client.get("/api/v1/trains")
    assert response.status_code == 200
    trains = response.json()
    assert len(trains) >= 10

    # Test duplicate train number rejection
    dup_payload = {
        "train_number": "20901",
        "train_name": "Duplicate Vande Bharat",
        "train_category": "Vande Bharat",
        "origin_station_id": 1,
        "destination_station_id": 2
    }
    dup_response = client.post("/api/v1/trains", json=dup_payload)
    assert dup_response.status_code == 400
    assert "Duplicate train error" in dup_response.json()["detail"]

def test_crossing_events_api(client):
    response = client.get("/api/v1/crossing-events")
    assert response.status_code == 200
    events = response.json()
    assert len(events) > 0
    first_ev = events[0]
    assert "train1_number" in first_ev
    assert "train2_number" in first_ev
    assert "location_name" in first_ev
    assert "scheduled_crossing_time" in first_ev

def test_overtaking_events_api(client):
    response = client.get("/api/v1/overtaking-events")
    assert response.status_code == 200
    events = response.json()
    assert len(events) > 0
    first_ev = events[0]
    assert "overtaking_train_number" in first_ev
    assert "overtaken_train_number" in first_ev

def test_yard_events_api(client):
    response = client.get("/api/v1/yard-events")
    assert response.status_code == 200
    events = response.json()
    assert len(events) > 0
    categories = [e["event_category"] for e in events]
    assert any("Loop line" in c for c in categories)

def test_timeline_api(client):
    corr_resp = client.get("/api/v1/corridors")
    corr_id = corr_resp.json()[0]["id"]

    response = client.get(f"/api/v1/timeline/corridor/{corr_id}")
    assert response.status_code == 200
    data = response.json()
    assert "stations" in data
    assert "trajectories" in data
    assert len(data["stations"]) > 0

def test_map_network_and_positions(client):
    net_resp = client.get("/api/v1/map/network")
    assert net_resp.status_code == 200
    net_data = net_resp.json()
    assert len(net_data["corridors"]) >= 5

    pos_resp = client.get("/api/v1/map/train-positions?minute_of_day=540") # 09:00 AM
    assert pos_resp.status_code == 200
    pos_data = pos_resp.json()
    assert pos_data["time_str"] == "09:00"
    assert "trains" in pos_data

def test_analysis_endpoints(client):
    corr_resp = client.get("/api/v1/corridors")
    corr_id = corr_resp.json()[0]["id"]

    cong_resp = client.get(f"/api/v1/analysis/corridor-congestion?corridor_id={corr_id}")
    assert cong_resp.status_code == 200
    assert "hourly_congestion" in cong_resp.json()

    cat_resp = client.get("/api/v1/analysis/category-comparison")
    assert cat_resp.status_code == 200
    assert "categories" in cat_resp.json()
