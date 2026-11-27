from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Time, Date,
    ForeignKey, Text, Index
)
from sqlalchemy.orm import relationship
from app.core.database import Base

# ==============================================================================
# 1. RAILWAY INFRASTRUCTURE: ZONES, DIVISIONS, STATIONS & PLATFORMS
# ==============================================================================

class RailwayZone(Base):
    __tablename__ = "railway_zones"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(10), unique=True, nullable=False, index=True) # WR, CR, NR, ER, SR, etc.
    name = Column(String(100), nullable=False) # Western Railway, Central Railway, etc.
    headquarters = Column(String(100), nullable=False) # Churchgate Mumbai, CSMT, etc.
    route_km = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    divisions = relationship("RailwayDivision", back_populates="zone", cascade="all, delete-orphan")
    stations = relationship("Station", back_populates="zone")
    corridors = relationship("Corridor", back_populates="zone")


class RailwayDivision(Base):
    __tablename__ = "railway_divisions"

    id = Column(Integer, primary_key=True, index=True)
    zone_id = Column(Integer, ForeignKey("railway_zones.id", ondelete="CASCADE"), nullable=False)
    code = Column(String(10), unique=True, nullable=False, index=True) # MMCT, BRC, ADI, BB, BSL, PA, etc.
    name = Column(String(100), nullable=False)
    headquarters = Column(String(100), nullable=False)
    route_km = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    zone = relationship("RailwayZone", back_populates="divisions")
    stations = relationship("Station", back_populates="division")


class Station(Base):
    __tablename__ = "stations"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(10), unique=True, nullable=False, index=True) # MMCT, BOR, DRD, ST, BRC, ADI, CSMT, PUNE, etc.
    name = Column(String(100), nullable=False, index=True)
    zone_id = Column(Integer, ForeignKey("railway_zones.id"), nullable=True)
    division_id = Column(Integer, ForeignKey("railway_divisions.id"), nullable=True)
    state = Column(String(50), nullable=True)
    district = Column(String(50), nullable=True)
    city = Column(String(50), nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    elevation = Column(Float, default=15.0) # meters above sea level
    number_of_platforms = Column(Integer, default=2)
    number_of_tracks = Column(Integer, default=2)
    loop_lines = Column(Integer, default=1)
    category = Column(String(20), default="NSG-2") # NSG-1 to NSG-6, SG, HG
    station_type = Column(String(30), default="Junction") # Terminal, Junction, Wayside, Central, Suburban
    track_gauge = Column(String(30), default="Broad Gauge 1676mm")
    electrification = Column(String(30), default="25kV AC 50Hz")
    is_junction = Column(Boolean, default=False)
    previous_station_code = Column(String(10), nullable=True)
    next_station_code = Column(String(10), nullable=True)
    distance_from_previous_km = Column(Float, default=0.0)
    distance_to_next_km = Column(Float, default=0.0)
    verified = Column(Boolean, default=True)
    source_reference = Column(String(100), default="Official Indian Railways Master")
    last_verified_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    zone = relationship("RailwayZone", back_populates="stations")
    division = relationship("RailwayDivision", back_populates="stations")
    corridor_stations = relationship("CorridorStation", back_populates="station")
    train_stops = relationship("TrainStop", back_populates="station")
    yard_events = relationship("StationYardEvent", back_populates="station")
    platforms = relationship("StationPlatform", back_populates="station", cascade="all, delete-orphan")
    aliases = relationship("StationAlias", back_populates="station", cascade="all, delete-orphan")


class StationAlias(Base):
    __tablename__ = "station_aliases"

    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True)
    alias_code = Column(String(10), nullable=False, index=True) # e.g. BCT for MMCT, CSTM/VT for CSMT
    alias_name = Column(String(100), nullable=False) # Bombay Central, Victoria Terminus
    is_historical = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    station = relationship("Station", back_populates="aliases")


class StationPlatform(Base):
    __tablename__ = "station_platforms"

    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True)
    platform_number = Column(String(10), nullable=False) # "1", "2", "3A", "PF-1"
    identification = Column(String(50), nullable=False) # e.g. "Mainline Down PF-1", "Harbour Line PF-2"
    length_meters = Column(Float, default=600.0) # Length in meters (standard 24 coach train = 580m)
    platform_type = Column(String(30), default="Island") # Island, Side, Bay, Passenger Terminal
    is_electrified = Column(Boolean, default=True)
    line_number = Column(String(20), default="Line 1")
    verified = Column(Boolean, default=True)
    source = Column(String(100), default="Engineering Section Plan")
    created_at = Column(DateTime, default=datetime.utcnow)

    station = relationship("Station", back_populates="platforms")

    __table_args__ = (
        Index("idx_stn_platform", "station_id", "platform_number", unique=True),
    )


# ==============================================================================
# 2. RAILWAY TRACK NETWORK: LINES, SECTIONS, SEGMENTS & DISTANCES
# ==============================================================================

class RailwayLine(Base):
    __tablename__ = "railway_lines"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(30), unique=True, nullable=False, index=True) # WR-MAIN, CR-THAL-GHAT, CR-BHOR-GHAT
    name = Column(String(100), nullable=False)
    line_type = Column(String(50), default="Main Line") # Main Line, Branch Line, Chord Line, Dedicated Freight
    track_gauge = Column(String(30), default="Broad Gauge 1676mm")
    electrification = Column(String(30), default="25kV AC Overhead")
    total_km = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)


class RailwaySection(Base):
    __tablename__ = "railway_sections"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True) # MMCT-VR, VR-DRD, DRD-ST, etc.
    name = Column(String(100), nullable=False)
    from_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    to_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    distance_km = Column(Float, nullable=False)
    max_permissible_speed = Column(Integer, default=130)
    tracks_count = Column(Integer, default=2) # 2 = Double Line, 4 = Quadruple
    signalling_type = Column(String(50), default="Automatic Block Signalling (ABS)")
    created_at = Column(DateTime, default=datetime.utcnow)

    from_station = relationship("Station", foreign_keys=[from_station_id])
    to_station = relationship("Station", foreign_keys=[to_station_id])


class RailwayTrackSegment(Base):
    __tablename__ = "railway_track_segments"

    id = Column(Integer, primary_key=True, index=True)
    section_id = Column(Integer, ForeignKey("railway_sections.id", ondelete="CASCADE"), nullable=False, index=True)
    sequence_number = Column(Integer, nullable=False)
    start_lat = Column(Float, nullable=False)
    start_lng = Column(Float, nullable=False)
    end_lat = Column(Float, nullable=False)
    end_lng = Column(Float, nullable=False)
    is_bridge = Column(Boolean, default=False)
    is_tunnel = Column(Boolean, default=False)
    speed_restriction_kmh = Column(Integer, nullable=True) # e.g. 30 km/h in Ghat curves
    tracks_count = Column(Integer, default=2)


class RailwayConnection(Base):
    __tablename__ = "railway_connections"

    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False)
    connected_station_id = Column(Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False)
    connection_type = Column(String(30), default="Main Route") # Main Route, Branch Junction, Yard Bypass, Chord
    distance_km = Column(Float, default=0.0)

    station = relationship("Station", foreign_keys=[station_id])
    connected_station = relationship("Station", foreign_keys=[connected_station_id])


class RailwayDistance(Base):
    __tablename__ = "railway_distances"

    id = Column(Integer, primary_key=True, index=True)
    previous_station_code = Column(String(10), nullable=False, index=True)
    current_station_code = Column(String(10), nullable=False, index=True)
    next_station_code = Column(String(10), nullable=True, index=True)
    section_name = Column(String(100), nullable=False)
    line_identifier = Column(String(50), default="Up/Down Main Line")
    distance_from_prev_km = Column(Float, nullable=False)
    cumulative_km = Column(Float, nullable=False)
    track_connection = Column(String(50), default="Double Line Broad Gauge")
    source = Column(String(100), default="Official Working Timetable (WTT) Chainage")
    verified_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("idx_prev_curr_stn", "previous_station_code", "current_station_code"),
    )


# ==============================================================================
# 3. CORRIDORS (DECISION-SUPPORT & SIMULATION)
# ==============================================================================

class Corridor(Base):
    __tablename__ = "corridors"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True) # MMCT-ADI, MMCT-ST, BSL-NK, NK-CSMT, CSMT-PUNE
    name = Column(String(150), nullable=False) # Mumbai Central – Ahmedabad
    zone_id = Column(Integer, ForeignKey("railway_zones.id"), nullable=True)
    origin_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    destination_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    total_distance_km = Column(Float, nullable=False)
    line_type = Column(String(50), default="Double / Quadruple Broad Gauge")
    max_permissible_speed = Column(Integer, default=130)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    zone = relationship("RailwayZone", back_populates="corridors")
    origin_station = relationship("Station", foreign_keys=[origin_station_id])
    destination_station = relationship("Station", foreign_keys=[destination_station_id])
    corridor_stations = relationship(
        "CorridorStation",
        back_populates="corridor",
        order_by="CorridorStation.sequence_number",
        cascade="all, delete-orphan"
    )
    crossing_events = relationship("CrossingEvent", back_populates="corridor")
    overtaking_events = relationship("OvertakingEvent", back_populates="corridor")


class CorridorStation(Base):
    __tablename__ = "corridor_stations"

    id = Column(Integer, primary_key=True, index=True)
    corridor_id = Column(Integer, ForeignKey("corridors.id", ondelete="CASCADE"), nullable=False, index=True)
    station_id = Column(Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True)
    sequence_number = Column(Integer, nullable=False)
    distance_from_origin_km = Column(Float, nullable=False)
    inter_station_distance_km = Column(Float, default=0.0)
    speed_limit_kmh = Column(Integer, default=130)
    tracks_count = Column(Integer, default=2)

    corridor = relationship("Corridor", back_populates="corridor_stations")
    station = relationship("Station", back_populates="corridor_stations")

    __table_args__ = (
        Index("idx_corridor_seq", "corridor_id", "sequence_number", unique=True),
    )


# ==============================================================================
# 4. TRAINS MASTER DATABASE, CATEGORIES, SCHEDULES & STOPS
# ==============================================================================

class TrainCategory(Base):
    __tablename__ = "train_categories"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, nullable=False, index=True) # VB, RAJ, SHT, SF, EXP, MEMU, EMU, PASS, SPL
    name = Column(String(50), nullable=False) # Vande Bharat, Rajdhani, Shatabdi, Superfast Express, MEMU, Suburban Local, Special
    service_group = Column(String(30), default="Superfast/Express") # Superfast/Express, Suburban/Local, Special Services, Freight
    description = Column(String(250), nullable=True)
    default_priority = Column(Integer, default=3)


class Train(Base):
    __tablename__ = "trains"

    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(20), unique=True, nullable=False, index=True) # 20901, 22954, 12951, 69174, etc.
    train_name = Column(String(120), nullable=False, index=True) # Gujarat Superfast Express, Mumbai Rajdhani, etc.
    train_category = Column(String(50), nullable=False, index=True) # Vande Bharat, Rajdhani, Shatabdi, Superfast, Mail/Express, MEMU, Local, Passenger, Special, Freight
    train_type = Column(String(50), default="Superfast Express") # Superfast, Express, MEMU Shuttle, Suburban Local, Festival Special
    origin_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    destination_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    origin_code = Column(String(10), nullable=True)
    destination_code = Column(String(10), nullable=True)
    frequency = Column(String(30), default="Daily") # Daily, Weekly, Bi-weekly, 6 Days a Week
    operating_days = Column(String(20), default="1111111") # Mon-Sun bitmask: 1=runs, 0=off
    scheduled_speed_kmh = Column(Float, default=95.0)
    max_speed_kmh = Column(Integer, default=130)
    rake_type = Column(String(50), default="LHB") # LHB, ICF, Trainset-18, EMU, MEMU, BOXNHL
    total_distance_km = Column(Float, default=0.0)
    duration_hours = Column(Integer, default=0)
    duration_minutes = Column(Integer, default=0)
    return_train_number = Column(String(20), nullable=True)
    priority = Column(Integer, default=3) # 1 highest (Vande Bharat/Rajdhani), 5 lowest (Freight)
    effective_from = Column(String(20), default="2026-01-01")
    is_cancelled = Column(Boolean, default=False)
    is_diverted = Column(Boolean, default=False)
    source_reference = Column(String(100), default="Official Indian Railways Master Timetable 2026")
    last_verified_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    origin_station = relationship("Station", foreign_keys=[origin_station_id])
    destination_station = relationship("Station", foreign_keys=[destination_station_id])
    stops = relationship("TrainStop", back_populates="train", order_by="TrainStop.sequence_number", cascade="all, delete-orphan")
    movements = relationship("TrainMovement", back_populates="train")
    live_status = relationship("TrainLiveStatus", back_populates="train", uselist=False, cascade="all, delete-orphan")


class TrainCategoryMapping(Base):
    __tablename__ = "train_category_mapping"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("trains.id", ondelete="CASCADE"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("train_categories.id", ondelete="CASCADE"), nullable=False, index=True)

    __table_args__ = (
        Index("idx_train_cat_map", "train_id", "category_id", unique=True),
    )


class TrainRunningDay(Base):
    __tablename__ = "train_running_days"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("trains.id", ondelete="CASCADE"), nullable=False, index=True)
    monday = Column(Boolean, default=True)
    tuesday = Column(Boolean, default=True)
    wednesday = Column(Boolean, default=True)
    thursday = Column(Boolean, default=True)
    friday = Column(Boolean, default=True)
    saturday = Column(Boolean, default=True)
    sunday = Column(Boolean, default=True)
    frequency_type = Column(String(30), default="Daily") # Daily, Weekly, Bi-weekly, 6 Days/Week


class TrainRoute(Base):
    __tablename__ = "train_routes"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("trains.id", ondelete="CASCADE"), nullable=False, index=True)
    corridor_id = Column(Integer, ForeignKey("corridors.id", ondelete="CASCADE"), nullable=False, index=True)
    direction = Column(String(10), nullable=False) # DOWN (Origin->Dest) or UP (Dest->Origin)
    variant_name = Column(String(50), default="Standard Main Line")
    is_primary = Column(Boolean, default=True)


class TrainStop(Base):
    __tablename__ = "train_stops"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("trains.id", ondelete="CASCADE"), nullable=False, index=True)
    station_id = Column(Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True)
    sequence_number = Column(Integer, nullable=False)
    arrival_time = Column(String(10), nullable=True) # "06:00" or null for origin
    departure_time = Column(String(10), nullable=True) # "06:05" or null for terminal
    halt_duration_minutes = Column(Integer, default=0)
    distance_km = Column(Float, default=0.0) # Cumulative distance from source
    distance_from_prev_km = Column(Float, default=0.0) # Inter-station distance
    day_count = Column(Integer, default=1) # Journey day 1, 2, 3
    platform_number = Column(String(10), default="1")
    is_through_pass = Column(Boolean, default=False) # true if train speeds past without halt
    is_technical_halt = Column(Boolean, default=False) # operational stop, no commercial booking
    line_identifier = Column(String(30), default="Main Line")

    train = relationship("Train", back_populates="stops")
    station = relationship("Station", back_populates="train_stops")

    __table_args__ = (
        Index("idx_train_stop_seq", "train_id", "sequence_number", unique=True),
        Index("idx_train_station", "train_id", "station_id"),
    )


class TrainSchedule(Base):
    __tablename__ = "train_schedules"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("trains.id", ondelete="CASCADE"), nullable=False, index=True)
    schedule_version = Column(String(30), default="IR-WTT-2026-V1")
    effective_from = Column(String(10), default="2026-01-01")
    effective_to = Column(String(10), nullable=True)
    authority = Column(String(100), default="Railway Board / CRIS Master Schedule")
    is_active = Column(Boolean, default=True)


class TrainSpecialPeriod(Base):
    __tablename__ = "train_special_periods"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("trains.id", ondelete="CASCADE"), nullable=False, index=True)
    special_name = Column(String(100), nullable=False) # e.g. "Diwali Special", "Summer Holiday Special"
    valid_from = Column(String(10), nullable=False) # e.g. "2026-10-15"
    valid_to = Column(String(10), nullable=False) # e.g. "2026-11-20"
    occasion = Column(String(50), default="Festival")
    notes = Column(String(200), nullable=True)


class TrainCancellation(Base):
    __tablename__ = "train_cancellations"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("trains.id", ondelete="CASCADE"), nullable=False, index=True)
    cancellation_date = Column(String(10), nullable=False)
    reason = Column(String(200), default="Non-Interlocking (NI) Yard Remodelling Work")
    source = Column(String(100), default="Division Control Office Bulletin")


class TrainDiversion(Base):
    __tablename__ = "train_diversions"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("trains.id", ondelete="CASCADE"), nullable=False, index=True)
    diversion_date = Column(String(10), nullable=False)
    diverted_via = Column(String(200), nullable=False) # e.g. "Diverted via Vasai Road - Diva - Panvel"
    reason = Column(String(200), default="Track Maintenance Block")


# ==============================================================================
# 5. LIVE RUNNING STATUS & TELEMETRY
# ==============================================================================

class TrainLiveStatus(Base):
    __tablename__ = "train_live_status"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("trains.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    current_station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    previous_station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    next_station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    expected_arrival = Column(String(10), nullable=True)
    expected_departure = Column(String(10), nullable=True)
    delay_minutes = Column(Integer, default=0) # positive for late, 0 for on-time
    status = Column(String(50), default="On Time") # On Time, Delayed, Departed, Rescheduled
    actual_platform = Column(String(10), default="1")
    current_speed_kmh = Column(Float, default=0.0)
    estimated_destination_arrival = Column(String(10), nullable=True)
    last_updated = Column(DateTime, default=datetime.utcnow)
    data_source_id = Column(Integer, ForeignKey("data_sources.id"), nullable=True)

    train = relationship("Train", back_populates="live_status")
    current_station = relationship("Station", foreign_keys=[current_station_id])
    prev_station = relationship("Station", foreign_keys=[previous_station_id])
    next_station = relationship("Station", foreign_keys=[next_station_id])


class StationLiveStatus(Base):
    __tablename__ = "station_live_status"

    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True)
    train_id = Column(Integer, ForeignKey("trains.id", ondelete="CASCADE"), nullable=False, index=True)
    scheduled_time = Column(String(10), nullable=False)
    expected_time = Column(String(10), nullable=False)
    delay_minutes = Column(Integer, default=0)
    platform_number = Column(String(10), default="1")
    platform_status = Column(String(30), default="Confirmed") # Announced, Confirmed, Changed, Not Available
    status = Column(String(30), default="Expected") # Arrived, Departed, Expected

    station = relationship("Station")
    train = relationship("Train")


class PlatformAssignment(Base):
    __tablename__ = "platform_assignments"

    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True)
    train_id = Column(Integer, ForeignKey("trains.id", ondelete="CASCADE"), nullable=False, index=True)
    platform_number = Column(String(10), nullable=False)
    assignment_type = Column(String(50), default="Scheduled Timetable") # 1. Infrastructure count, 2. Scheduled assignment, 3. Announced, 4. Confirmed Live
    confidence_level = Column(Float, default=0.95)
    confirmed_source = Column(String(100), default="Station Master Log")
    updated_at = Column(DateTime, default=datetime.utcnow)

    station = relationship("Station")
    train = relationship("Train")


# ==============================================================================
# 6. RAILWAY OPERATIONAL EVENTS: CROSSINGS, OVERTAKINGS, YARD & CONFLICTS
# ==============================================================================

class RailwayOperationalEvent(Base):
    __tablename__ = "railway_operational_events"

    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey("stations.id"), nullable=True, index=True)
    train1_id = Column(Integer, ForeignKey("trains.id"), nullable=False, index=True)
    train2_id = Column(Integer, ForeignKey("trains.id"), nullable=True, index=True)
    event_type = Column(String(50), nullable=False) # Crossing, Overtaking, Overtaken, Junction Meet, Yard Movement, Loco Reversal
    event_date = Column(String(10), default="2026-11-27")
    scheduled_time = Column(String(10), nullable=False)
    actual_time = Column(String(10), nullable=True)
    train1_direction = Column(String(10), default="DOWN")
    train2_direction = Column(String(10), default="UP")
    track_or_line = Column(String(50), default="Main Line")
    verification_status = Column(String(30), default="Predicted") # Verified, Predicted, Simulated
    confidence_score = Column(Float, default=0.95)
    data_source_id = Column(Integer, ForeignKey("data_sources.id"), nullable=True)
    notes = Column(Text, nullable=True)

    station = relationship("Station", foreign_keys=[station_id])
    train1 = relationship("Train", foreign_keys=[train1_id])
    train2 = relationship("Train", foreign_keys=[train2_id])


class TrainMovement(Base):
    __tablename__ = "train_movements"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("trains.id", ondelete="CASCADE"), nullable=False, index=True)
    corridor_id = Column(Integer, ForeignKey("corridors.id", ondelete="CASCADE"), nullable=False, index=True)
    section_from_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    section_to_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    scheduled_entry_time = Column(String(10), nullable=False)
    scheduled_exit_time = Column(String(10), nullable=False)
    actual_entry_time = Column(String(10), nullable=True)
    actual_exit_time = Column(String(10), nullable=True)
    movement_date = Column(String(10), default="2026-11-27")
    movement_status = Column(String(30), default="On Time")
    data_source_id = Column(Integer, ForeignKey("data_sources.id"), nullable=True)
    confidence_score = Column(Float, default=1.0)

    train = relationship("Train", back_populates="movements")
    from_station = relationship("Station", foreign_keys=[section_from_station_id])
    to_station = relationship("Station", foreign_keys=[section_to_station_id])


class CrossingEvent(Base):
    __tablename__ = "crossing_events"

    id = Column(Integer, primary_key=True, index=True)
    corridor_id = Column(Integer, ForeignKey("corridors.id", ondelete="CASCADE"), nullable=False, index=True)
    train1_id = Column(Integer, ForeignKey("trains.id"), nullable=False, index=True)
    train2_id = Column(Integer, ForeignKey("trains.id"), nullable=False, index=True)
    station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    section_from_station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    section_to_station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    event_date = Column(String(10), default="2026-11-27")
    scheduled_crossing_time = Column(String(10), nullable=False)
    actual_crossing_time = Column(String(10), nullable=True)
    train1_direction = Column(String(10), default="DOWN")
    train2_direction = Column(String(10), default="UP")
    train1_scheduled_arr = Column(String(10), nullable=True)
    train1_scheduled_dep = Column(String(10), nullable=True)
    train2_scheduled_arr = Column(String(10), nullable=True)
    train2_scheduled_dep = Column(String(10), nullable=True)
    verification_status = Column(String(30), default="Predicted")
    confidence_score = Column(Float, default=0.95)
    data_source_id = Column(Integer, ForeignKey("data_sources.id"), nullable=True)
    notes = Column(Text, nullable=True)

    corridor = relationship("Corridor", back_populates="crossing_events")
    train1 = relationship("Train", foreign_keys=[train1_id])
    train2 = relationship("Train", foreign_keys=[train2_id])
    station = relationship("Station", foreign_keys=[station_id])
    section_from = relationship("Station", foreign_keys=[section_from_station_id])
    section_to = relationship("Station", foreign_keys=[section_to_station_id])


class OvertakingEvent(Base):
    __tablename__ = "overtaking_events"

    id = Column(Integer, primary_key=True, index=True)
    corridor_id = Column(Integer, ForeignKey("corridors.id", ondelete="CASCADE"), nullable=False, index=True)
    overtaking_train_id = Column(Integer, ForeignKey("trains.id"), nullable=False, index=True)
    overtaken_train_id = Column(Integer, ForeignKey("trains.id"), nullable=False, index=True)
    station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    section_from_station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    section_to_station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    event_date = Column(String(10), default="2026-11-27")
    scheduled_overtake_time = Column(String(10), nullable=False)
    actual_overtake_time = Column(String(10), nullable=True)
    direction = Column(String(10), default="DOWN")
    scheduled_time_diff_min = Column(Integer, default=5)
    overtaken_halt_minutes = Column(Integer, default=15)
    verification_status = Column(String(30), default="Predicted")
    confidence_score = Column(Float, default=0.92)
    data_source_id = Column(Integer, ForeignKey("data_sources.id"), nullable=True)
    notes = Column(Text, nullable=True)

    corridor = relationship("Corridor", back_populates="overtaking_events")
    overtaking_train = relationship("Train", foreign_keys=[overtaking_train_id])
    overtaken_train = relationship("Train", foreign_keys=[overtaken_train_id])
    station = relationship("Station", foreign_keys=[station_id])
    section_from = relationship("Station", foreign_keys=[section_from_station_id])
    section_to = relationship("Station", foreign_keys=[section_to_station_id])


class StationYardEvent(Base):
    __tablename__ = "station_yard_events"

    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True)
    train_id = Column(Integer, ForeignKey("trains.id"), nullable=True)
    event_category = Column(String(50), nullable=False) # Platform traffic, Loop line traffic, Yard traffic, Siding traffic, Through traffic, Arrival traffic, Departure traffic, Shunting records
    track_number = Column(String(20), default="PF-1")
    entry_time = Column(String(10), nullable=False)
    exit_time = Column(String(10), nullable=False)
    duration_minutes = Column(Integer, default=10)
    event_date = Column(String(10), default="2026-11-27")
    shunting_details = Column(String(200), nullable=True)
    status = Column(String(30), default="Completed")
    verification_status = Column(String(30), default="Verified")
    data_source_id = Column(Integer, ForeignKey("data_sources.id"), nullable=True)

    station = relationship("Station", back_populates="yard_events")
    train = relationship("Train")


class TrafficRecord(Base):
    __tablename__ = "traffic_records"

    id = Column(Integer, primary_key=True, index=True)
    corridor_id = Column(Integer, ForeignKey("corridors.id", ondelete="CASCADE"), nullable=False, index=True)
    station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    record_date = Column(String(10), default="2026-11-27")
    hour_of_day = Column(Integer, nullable=False)
    total_trains = Column(Integer, default=0)
    passenger_trains = Column(Integer, default=0)
    freight_trains = Column(Integer, default=0)
    average_speed_kmh = Column(Float, default=75.0)
    congestion_index = Column(Float, default=0.45)
    verification_status = Column(String(30), default="Verified")


# ==============================================================================
# 7. DATA SOURCES, DATASET VERSIONS, AUDIT & CORRECTION LOGS
# ==============================================================================

class DataSource(Base):
    __tablename__ = "data_sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False) # FOIS, COA, NTES, OpenRailwayMap, DataMeet, Working Timetable
    source_type = Column(String(50), default="Railway Internal")
    description = Column(String(250), nullable=True)
    reliability_score = Column(Float, default=0.98)
    is_authorized = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class DatasetVersion(Base):
    __tablename__ = "dataset_versions"

    id = Column(Integer, primary_key=True, index=True)
    version_name = Column(String(50), unique=True, nullable=False) # e.g. "IR-MASTER-2026.11"
    source_name = Column(String(100), nullable=False)
    total_trains = Column(Integer, default=0)
    total_stations = Column(Integer, default=0)
    total_stops = Column(Integer, default=0)
    total_sections = Column(Integer, default=0)
    total_platforms = Column(Integer, default=0)
    total_special_trains = Column(Integer, default=0)
    duplicate_records_count = Column(Integer, default=0)
    missing_info_count = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    last_synchronized = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)


class DataImportLog(Base):
    __tablename__ = "data_import_logs"

    id = Column(Integer, primary_key=True, index=True)
    source_name = Column(String(100), nullable=False)
    import_type = Column(String(50), nullable=False) # STATIONS, TRAINS, TIMETABLE, TRACKS, PLATFORMS
    records_imported = Column(Integer, default=0)
    status = Column(String(30), default="SUCCESS") # SUCCESS, FAILED, PARTIAL
    error_details = Column(Text, nullable=True)
    imported_at = Column(DateTime, default=datetime.utcnow)


class DataCorrectionLog(Base):
    __tablename__ = "data_correction_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    table_name = Column(String(50), nullable=False)
    record_id = Column(String(50), nullable=False)
    field_name = Column(String(50), nullable=False)
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=False)
    reason = Column(String(250), nullable=False)
    corrected_at = Column(DateTime, default=datetime.utcnow)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)
    role = Column(String(30), default="Traffic Controller")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(String(50), nullable=True)
    details = Column(Text, nullable=True)
    ip_address = Column(String(50), default="127.0.0.1")
    timestamp = Column(DateTime, default=datetime.utcnow)
