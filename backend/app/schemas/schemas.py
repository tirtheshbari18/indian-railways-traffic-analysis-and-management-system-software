from typing import List, Optional, Any, Dict
from pydantic import BaseModel, ConfigDict
from datetime import datetime

# Railway Zone Schemas
class RailwayZoneBase(BaseModel):
    code: str
    name: str
    headquarters: str

class RailwayZoneResponse(RailwayZoneBase):
    id: int
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

# Railway Division Schemas
class RailwayDivisionBase(BaseModel):
    zone_id: int
    code: str
    name: str
    headquarters: str

class RailwayDivisionResponse(RailwayDivisionBase):
    id: int
    created_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

# Station Schemas
class StationBase(BaseModel):
    code: str
    name: str
    zone_id: Optional[int] = None
    division_id: Optional[int] = None
    state: Optional[str] = None
    latitude: float
    longitude: float
    number_of_platforms: int = 2
    number_of_tracks: int = 2
    loop_lines: int = 1
    category: str = "NSG-2"
    electrification: str = "25kV AC"
    is_junction: bool = False
    verified: bool = True

class StationCreate(StationBase):
    pass

class StationResponse(StationBase):
    id: int
    created_at: Optional[datetime] = None
    zone_code: Optional[str] = None
    division_code: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

# Corridor Station Schemas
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

# Corridor Schemas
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

# Train Stop Schemas
class TrainStopBase(BaseModel):
    station_id: int
    sequence_number: int
    arrival_time: Optional[str] = None
    departure_time: Optional[str] = None
    halt_duration_minutes: int = 0
    distance_km: float = 0.0
    day_count: int = 1
    platform_number: str = "1"
    is_through_pass: bool = False

class TrainStopCreate(TrainStopBase):
    pass

class TrainStopResponse(TrainStopBase):
    id: int
    train_id: int
    station_code: Optional[str] = None
    station_name: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

# Train Schemas
class TrainBase(BaseModel):
    train_number: str
    train_name: str
    train_category: str
    origin_station_id: int
    destination_station_id: int
    operating_days: str = "1111111"
    scheduled_speed_kmh: float = 95.0
    max_speed_kmh: int = 130
    rake_type: str = "LHB"
    total_distance_km: float = 0.0
    return_train_number: Optional[str] = None
    priority: int = 3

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

# Crossing Event Schemas
class CrossingEventBase(BaseModel):
    corridor_id: int
    train1_id: int
    train2_id: int
    station_id: Optional[int] = None
    section_from_station_id: Optional[int] = None
    section_to_station_id: Optional[int] = None
    event_date: str = "2026-11-16"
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

# Overtaking Event Schemas
class OvertakingEventBase(BaseModel):
    corridor_id: int
    overtaking_train_id: int
    overtaken_train_id: int
    station_id: Optional[int] = None
    section_from_station_id: Optional[int] = None
    section_to_station_id: Optional[int] = None
    event_date: str = "2026-11-16"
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

# Station Yard Event Schemas
class StationYardEventBase(BaseModel):
    station_id: int
    train_id: Optional[int] = None
    event_category: str
    track_number: str = "PF-1"
    entry_time: str
    exit_time: str
    duration_minutes: int = 10
    event_date: str = "2026-11-16"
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

# Intermediate Analysis Schemas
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

# Dashboard Stats Schema
class DashboardStatsResponse(BaseModel):
    total_trains_registered: int
    total_railway_stations: int
    total_railway_corridors: int
    daily_train_movements: int
    crossing_events_count: int
    overtaking_events_count: int
    overtaken_train_events_count: int
    station_yard_traffic_records: int
    data_verification_summary: Dict[str, int]
    train_category_distribution: Dict[str, int]
    corridor_traffic_summary: List[Dict[str, Any]]

# Audit Log & Data Source
class DataSourceResponse(BaseModel):
    id: int
    name: str
    source_type: str
    description: Optional[str] = None
    reliability_score: float
    is_authorized: bool
    model_config = ConfigDict(from_attributes=True)
