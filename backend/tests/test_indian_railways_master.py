import pytest

def test_train_22954_gujarat_express_exists(client):
    """Verify train 22954 Gujarat Superfast Express is registered with full stops."""
    res = client.get("/api/v1/trains/number/22954")
    assert res.status_code == 200
    data = res.json()
    assert data["train_number"] == "22954"
    assert "Gujarat" in data["train_name"]
    assert data["train_category"] == "Superfast"

    # Verify stops include Dahanu Road (DRD), Boisar (BOR), Palghar (PLG), Borivali (BVI), Mumbai Central (MMCT)
    stop_codes = [s["station_code"] for s in data["stops"]]
    assert "ADI" in stop_codes
    assert "ST" in stop_codes
    assert "DRD" in stop_codes
    assert "BOR" in stop_codes
    assert "PLG" in stop_codes
    assert "BVI" in stop_codes
    assert "MMCT" in stop_codes

    # Verify route order (DRD must come before BOR in UP direction towards MMCT)
    drd_idx = stop_codes.index("DRD")
    bor_idx = stop_codes.index("BOR")
    bvi_idx = stop_codes.index("BVI")
    mmct_idx = stop_codes.index("MMCT")
    assert drd_idx < bor_idx < bvi_idx <= mmct_idx

def test_boisar_dahanu_road_services_count(client):
    """
    Module 6 critical test:
    Verify Boisar (BOR) to Dahanu Road (DRD) and bidirectional services
    exceed 40 authentic train services with MEMU, suburban local, and express services.
    """
    res_down = client.get("/api/v1/trains/between-stations?from_station=BOR&to_station=DRD")
    assert res_down.status_code == 200
    data_down = res_down.json()
    down_count = data_down["total_services_found"]
    assert down_count >= 15

    res_up = client.get("/api/v1/trains/between-stations?from_station=DRD&to_station=BOR")
    assert res_up.status_code == 200
    data_up = res_up.json()
    up_count = data_up["total_services_found"]
    assert up_count >= 20

    # Total combined corridor services must be >= 40
    total_corridor_services = down_count + up_count
    assert total_corridor_services >= 40, f"Expected >= 40 services, got {total_corridor_services}"

    # Verify train 22954 is in the UP search results
    up_train_numbers = [t["train_number"] for t in data_up["trains"]]
    assert "22954" in up_train_numbers

    # Verify distance between Boisar and Dahanu Road is ~24 km
    sample_train = data_up["trains"][0]
    assert 20.0 <= sample_train["distance_km"] <= 30.0

def test_all_18_railway_zones_and_divisions(client):
    """Module 8: Verify all 18 Indian Railways zones and 70+ divisions exist."""
    res_zones = client.get("/api/v1/zones")
    assert res_zones.status_code == 200
    zones = res_zones.json()
    assert len(zones) >= 18
    zone_codes = set(z["code"] for z in zones)
    expected_zones = {"WR", "CR", "NR", "ER", "SR", "SER", "SCR", "NCR", "NER", "NFR", "ECR", "ECoR", "SWR", "WCR", "NWR", "SECR", "METRO", "KR"}
    assert expected_zones.issubset(zone_codes)

    res_divs = client.get("/api/v1/zones/divisions")
    assert res_divs.status_code == 200
    divs = res_divs.json()
    assert len(divs) >= 70

def test_station_platform_infrastructure(client):
    """Module 3: Verify station platform management and infrastructure levels."""
    res = client.get("/api/v1/platforms/MMCT")
    assert res.status_code == 200
    data = res.json()
    assert data["station_code"] == "MMCT"
    assert data["infrastructure_platform_count"] >= 7
    assert len(data["platforms"]) >= 7
    assert "platform_assignment_levels" in data

    # Verify Boisar platforms
    res_bor = client.get("/api/v1/platforms/BOR")
    assert res_bor.status_code == 200
    data_bor = res_bor.json()
    assert data_bor["infrastructure_platform_count"] == 3

def test_railway_distances_and_chainage(client):
    """Module 5: Verify verified chainage and inter-station distances."""
    res = client.get("/api/v1/distances/between?from_station=BOR&to_station=DRD")
    assert res.status_code == 200
    data = res.json()
    assert data["from_station_code"] == "BOR"
    assert data["to_station_code"] == "DRD"
    assert data["railway_distance_km"] == 24.0
    assert data["is_published_chainage"] is True

def test_live_train_running_telemetry(client):
    """Module 7: Verify live train running telemetry format."""
    res = client.get("/api/v1/live/train/22954")
    assert res.status_code == 200
    data = res.json()
    assert data["train_number"] == "22954"
    assert "delay_minutes" in data
    assert "status" in data
    assert "current_speed_kmh" in data
    assert "journey_completion_percent" in data
    assert data["is_live_telemetry"] is True

def test_map_layers_api(client):
    """Module 4: Verify 17 map layers definition and color mapping."""
    res = client.get("/api/v1/map/layers")
    assert res.status_code == 200
    data = res.json()
    assert data["total_layers"] == 17
    assert "WR" in data["zone_colors"]
    assert "CR" in data["zone_colors"]

def test_admin_dataset_and_anomalies(client):
    """Module 10: Verify dataset version tracking and anomaly diagnostics."""
    res_ver = client.get("/api/v1/admin/dataset-versions")
    assert res_ver.status_code == 200
    versions = res_ver.json()
    assert len(versions) >= 1
    assert "IR-MASTER" in versions[0]["version_name"]

    res_anom = client.get("/api/v1/admin/anomalies")
    assert res_anom.status_code == 200
    anom = res_anom.json()
    assert anom["duplicate_trains_count"] == 0
    assert anom["verified_status_pct"] >= 95.0
