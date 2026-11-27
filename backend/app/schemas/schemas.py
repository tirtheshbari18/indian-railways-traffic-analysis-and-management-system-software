from typing import List, Optional, Any, Dict
from pydantic import BaseModel, ConfigDict
from datetime import datetime

# ==============================================================================
# 1. RAILWAY ZONES & DIVISIONS
# ==============================================================================

class RailwayZoneBase(BaseModel):
    code: str
    name: str
    headquarters: str
    route_km: float = 0.0

class RailwayZoneResponse(RailwayZoneBase):
    id: int
    stations_count: int = 0
    trains_count: int = 0
    divisions_count: int = 0
    divisions: Optional[List[Dict[str, Any]]] = []
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

class RailwayDivisionBase(BaseModel):
    zone_id: int
    code: str
    name: str
    headquarters: str
    route_km: float = 0.0

class RailwayDivisionResponse(RailwayDivisionBase):
    id: int
    zone_code: Optional[str] = None
    zone_name: Optional[str] = None
    stations_count: int = 0
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)


# ==============================================================================
# 2. STATIONS & PLATFORMS
# ==============================================================================

class StationPlatformBase(BaseModel):
    platform_number: str
    identification: str
    length_meters: float = 600.0
    platform_type: str = "Island"
    is_electrified: bool = True
    line_number: str = "Line 1"
    verified: bool = True
    source: str = "Engineering Section Plan"

class StationPlatformResponse(StationPlatformBase):
    id: int
    station_id: Optional[int] = None
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

class StationAliasResponse(BaseModel):
    id: int
    station_id: int
    alias_code: str
    alias_name: str
    is_historical: bool = True
    model_config = ConfigDict(from_attributes=True)

class StationBase(BaseModel):
    code: str
    name: str
    zone_id: Optional[int] = None
    division_id: Optional[int] = None
    state: Optional[str] = None
    district: Optional[str] = None
    city: Optional[str] = None
    latitude: float
    longitude: float
    elevation: float = 15.0
    number_of_platforms: int = 2
    number_of_tracks: int = 2
    loop_lines: int = 1
    category: str = "NSG-2"
    station_type: str = "Junction"
    track_gauge: str = "Broad Gauge 1676mm"
    electrification: str = "25kV AC 50Hz"
    is_junction: bool = False
    previous_station_code: Optional[str] = None
    next_station_code: Optional[str] = None
    distance_from_previous_km: float = 0.0
    distance_to_next_km: float = 0.0
    verified: bool = True
    source_reference: Optional[str] = "Official Indian Railways Master"

class StationCreate(StationBase):
    pass

class StationResponse(StationBase):
    id: int
    created_at: Optional[datetime] = None
    zone_code: Optional[str] = None
    zone_name: Optional[str] = None
    division_code: Optional[str] = None
    division_name: Optional[str] = None
    platforms: Optional[List[StationPlatformResponse]] = []
    aliases: Optional[List[StationAliasResponse]] = []
    model_config = ConfigDict(from_attributes=True)


# ==============================================================================
# 3. RAILWAY DISTANCES & CHAINAGE
# ==============================================================================

class RailwayDistanceResponse(BaseModel):
    id: int
    previous_station_code: str
    current_station_code: str
    next_station_code: Optional[str] = None
    section_name: str
    line_identifier: str
    distance_from_prev_km: float
    cumulative_km: float
    track_connection: str
    source: str
    verified_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)


# ==============================================================================
# 4. CORRIDOR & CORRIDOR STATIONS
# ==============================================================================

class CorridorStationBase(BaseModel):
    station_id: int
    sequence_number: int
    distance_from_origin_km: float
    inter_station_distance_km: float = 0.0
    speed_limit_kmh: int = 130
    tracks_count: int = 2

class CorridorStationCreate(CorridorStationBase):
    pass

class CorridorStationResponse(CorridorStationBase):
    id: int
    corridor_id: int
    station: Optional[StationResponse] = None
    model_config = ConfigDict(from_attributes=True)

class CorridorBase(BaseModel):
    code: str
    name: str
    zone_id: Optional[int] = None
    origin_station_id: int
    destination_station_id: int
    total_distance_km: float
    line_type: str = "Double / Quadruple Broad Gauge"
    max_permissible_speed: int = 130
    description: Optional[str] = None

class CorridorCreate(CorridorBase):
    station_ids_in_order: Optional[List[int]] = None

class CorridorResponse(CorridorBase):
    id: int
    created_at: Optional[datetime] = None
    origin_station_code: Optional[str] = None
    origin_station_name: Optional[str] = None
    destination_station_code: Optional[str] = None
    destination_station_name: Optional[str] = None
    corridor_stations: Optional[List[CorridorStationResponse]] = []
    model_config = ConfigDict(from_attributes=True)


# ==============================================================================
# 5. TRAINS MASTER & TIMETABLE STOPS
# ==============================================================================

class TrainStopBase(BaseModel):
    station_id: int
    sequence_number: int
    arrival_time: Optional[str] = None
    departure_time: Optional[str] = None
    halt_duration_minutes: int = 0
    distance_km: float = 0.0
    distance_from_prev_km: float = 0.0
    day_count: int = 1
    platform_number: str = "1"
    is_through_pass: bool = False
    is_technical_halt: bool = False
    line_identifier: str = "Main Line"

class TrainStopCreate(TrainStopBase):
    pass

class TrainStopResponse(TrainStopBase):
    id: int
    train_id: int
    station_code: Optional[str] = None
    station_name: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class TrainBase(BaseModel):
    train_number: str
    train_name: str
    train_category: str
    train_type: str = "Superfast Express"
    origin_station_id: int
    destination_station_id: int
    frequency: str = "Daily"
    operating_days: str = "1111111"
    scheduled_speed_kmh: float = 95.0
    max_speed_kmh: int = 130
    rake_type: str = "LHB"
    total_distance_km: float = 0.0
    duration_hours: int = 0
    duration_minutes: int = 0
    return_train_number: Optional[str] = None
    priority: int = 3
    is_cancelled: bool = False
    is_diverted: bool = False
    source_reference: Optional[str] = "Official Indian Railways Master Timetable 2026"

class TrainCreate(TrainBase):
    stops: Optional[List[TrainStopCreate]] = []

class TrainResponse(TrainBase):
    id: int
    created_at: Optional[datetime] = None
    origin_code: Optional[str] = None
    origin_name: Optional[str] = None
    destination_code: Optional[str] = None
    destination_name: Optional[str] = None
    stops: Optional[List[TrainStopResponse]] = []
    model_config = ConfigDict(from_attributes=True)


# ==============================================================================
# 6. TRAINS BETWEEN STATIONS (SEARCH ENGINE)
# ==============================================================================

class TrainsBetweenStationsItem(BaseModel):
    train_id: int
    train_number: str
    train_name: str
    train_category: str
    train_type: str
    origin_code: str
    origin_name: str
    destination_code: str
    destination_name: str
    from_station_code: str
    from_station_name: str
    to_station_code: str
    to_station_name: str
    departure_time: str
    arrival_time: str
    duration_hours: int
    duration_minutes: int
    duration_formatted: str
    distance_km: float
    operating_days: str
    runs_on_day: bool
    platform_from: str
    platform_to: str
    intermediate_stops_count: int
    intermediate_stops: List[Dict[str, Any]] = []
    live_status: Optional[Dict[str, Any]] = None

class TrainsBetweenStationsResponse(BaseModel):
    from_station: StationResponse
    to_station: StationResponse
    journey_date: Optional[str] = None
    day_of_week: Optional[str] = None
    total_services_found: int
    stopping_services_count: int
    pass_through_services_count: int
    trains: List[TrainsBetweenStationsItem]
    data_source: str = "Verified Indian Railways Master Timetable (CRIS/WTT)"
    disclaimer: str = "Decision-support timetable query. Check official NTES for live unannounced modifications."


# ==============================================================================
# 7. LIVE TRAIN STATUS & TELEMETRY
# ==============================================================================

class TrainLiveStatusResponse(BaseModel):
    train_number: str
    train_name: str
    train_category: str
    current_station: Optional[str] = None
    previous_station: Optional[str] = None
    next_station: Optional[str] = None
    expected_arrival: Optional[str] = None
    expected_departure: Optional[str] = None
    delay_minutes: int = 0
    delay_formatted: str = "On Time"
    status: str = "On Time"
    actual_platform: str = "1"
    current_speed_kmh: float = 0.0
    estimated_destination_arrival: Optional[str] = None
    journey_completion_percent: float = 0.0
    last_updated: Optional[datetime] = None
    source_name: str = "NTES / Axle Counter Feed"
    is_live_telemetry: bool = True


# ==============================================================================
# 8. OPERATIONAL EVENTS: CROSSINGS, OVERTAKINGS & YARD
# ==============================================================================

class CrossingEventBase(BaseModel):
    corridor_id: int
    train1_id: int
    train2_id: int
    station_id: Optional[int] = None
    section_from_station_id: Optional[int] = None
    section_to_station_id: Optional[int] = None
    event_date: str = "2026-11-27"
    scheduled_crossing_time: str
    actual_crossing_time: Optional[str] = None
    train1_direction: str = "DOWN"
    train2_direction: str = "UP"
    train1_scheduled_arr: Optional[str] = None
    train1_scheduled_dep: Optional[str] = None
    train2_scheduled_arr: Optional[str] = None
    train2_scheduled_dep: Optional[str] = None
    verification_status: str = "Predicted"
    confidence_score: float = 0.95
    data_source_id: Optional[int] = None
    notes: Optional[str] = None

class CrossingEventCreate(CrossingEventBase):
    pass

class CrossingEventResponse(CrossingEventBase):
    id: int
    train1_number: Optional[str] = None
    train1_name: Optional[str] = None
    train1_category: Optional[str] = None
    train2_number: Optional[str] = None
    train2_name: Optional[str] = None
    train2_category: Optional[str] = None
    location_name: Optional[str] = None
    corridor_name: Optional[str] = None
    source_name: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class OvertakingEventBase(BaseModel):
    corridor_id: int
    overtaking_train_id: int
    overtaken_train_id: int
    station_id: Optional[int] = None
    section_from_station_id: Optional[int] = None
    section_to_station_id: Optional[int] = None
    event_date: str = "2026-11-27"
    scheduled_overtake_time: str
    actual_overtake_time: Optional[str] = None
    direction: str = "DOWN"
    scheduled_time_diff_min: int = 5
    overtaken_halt_minutes: int = 15
    verification_status: str = "Predicted"
    confidence_score: float = 0.92
    data_source_id: Optional[int] = None
    notes: Optional[str] = None

class OvertakingEventCreate(OvertakingEventBase):
    pass

class OvertakingEventResponse(OvertakingEventBase):
    id: int
    overtaking_train_number: Optional[str] = None
    overtaking_train_name: Optional[str] = None
    overtaking_category: Optional[str] = None
    overtaken_train_number: Optional[str] = None
    overtaken_train_name: Optional[str] = None
    overtaken_category: Optional[str] = None
    location_name: Optional[str] = None
    corridor_name: Optional[str] = None
    source_name: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class StationYardEventBase(BaseModel):
    station_id: int
    train_id: Optional[int] = None
    event_category: str
    track_number: str = "PF-1"
    entry_time: str
    exit_time: str
    duration_minutes: int = 10
    event_date: str = "2026-11-27"
    shunting_details: Optional[str] = None
    status: str = "Completed"
    verification_status: str = "Verified"
    data_source_id: Optional[int] = None

class StationYardEventCreate(StationYardEventBase):
    pass

class StationYardEventResponse(StationYardEventBase):
    id: int
    station_code: Optional[str] = None
    station_name: Optional[str] = None
    train_number: Optional[str] = None
    train_name: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)


# ==============================================================================
# 9. INTERMEDIATE ANALYSIS & DASHBOARD STATS
# ==============================================================================

class IntermediateStationItem(BaseModel):
    sequence: int
    station_id: int
    station_code: str
    station_name: str
    distance_from_origin: float
    distance_from_previous: float
    platforms: int
    loop_lines: int
    trains_stopping_count: int
    trains_passing_count: int
    stopping_trains: List[Dict[str, Any]] = []
    passing_trains: List[Dict[str, Any]] = []
    yard_records_count: int = 0
    crossing_count: int = 0
    overtaking_count: int = 0

class IntermediateSectionAnalysisResponse(BaseModel):
    corridor_id: int
    corridor_name: str
    from_station_code: str
    from_station_name: str
    to_station_code: str
    to_station_name: str
    total_distance_km: float
    intermediate_stations_count: int
    intermediate_stations: List[IntermediateStationItem]
    total_trains_through_section: int
    crossing_events_in_section: List[CrossingEventResponse]
    overtaking_events_in_section: List[OvertakingEventResponse]
    yard_events_in_section: List[StationYardEventResponse]

class DashboardStatsResponse(BaseModel):
    total_trains_registered: int
    total_railway_stations: int
    total_railway_corridors: int
    daily_train_movements: int
    crossing_events_count: int
    overtaking_events_count: int
    overtaken_train_events_count: int
    station_yard_traffic_records: int
    total_railway_zones: int = 18
    total_railway_divisions: int = 70
    total_verified_platforms: int = 150
    data_verification_summary: Dict[str, int]
    train_category_distribution: Dict[str, int]
    corridor_traffic_summary: List[Dict[str, Any]]
    dataset_version: str = "IR-MASTER-2026.11"
    last_sync_timestamp: Optional[str] = None


# ==============================================================================
# 10. ADMIN & DATA MANAGEMENT
# ==============================================================================

class DataSourceResponse(BaseModel):
    id: int
    name: str
    source_type: str
    description: Optional[str] = None
    reliability_score: float
    is_authorized: bool
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

class DatasetVersionResponse(BaseModel):
    id: int
    version_name: str
    source_name: str
    total_trains: int
    total_stations: int
    total_stops: int
    total_sections: int
    total_platforms: int
    total_special_trains: int
    duplicate_records_count: int
    missing_info_count: int
    is_active: bool
    last_synchronized: Optional[datetime] = None
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

class DataCorrectionRequest(BaseModel):
    table_name: str
    record_id: str
    field_name: str
    new_value: str
    reason: str

class DataAnomalyReport(BaseModel):
    duplicate_trains_count: int
    duplicate_trains: List[Dict[str, Any]] = []
    missing_intermediate_stations: List[Dict[str, Any]] = []
    invalid_distances: List[Dict[str, Any]] = []
    timetable_inconsistencies: List[Dict[str, Any]] = []
    verified_status_pct: float
