from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Time, Date,
    ForeignKey, Text, Index
)
from sqlalchemy.orm import relationship
from app.core.database import Base

class RailwayZone(Base):
    __tablename__ = "railway_zones"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(10), unique=True, nullable=False, index=True) # e.g. WR, CR, NR
    name = Column(String(100), nullable=False) # Western Railway, Central Railway
    headquarters = Column(String(100), nullable=False) # Churchgate, Mumbai; CSMT Mumbai
    created_at = Column(DateTime, default=datetime.utcnow)

    divisions = relationship("RailwayDivision", back_populates="zone", cascade="all, delete-orphan")
    stations = relationship("Station", back_populates="zone")
    corridors = relationship("Corridor", back_populates="zone")


class RailwayDivision(Base):
    __tablename__ = "railway_divisions"

    id = Column(Integer, primary_key=True, index=True)
    zone_id = Column(Integer, ForeignKey("railway_zones.id", ondelete="CASCADE"), nullable=False)
    code = Column(String(10), unique=True, nullable=False, index=True) # MMCT, BRC, ADI, BB, BSL, PA
    name = Column(String(100), nullable=False) # Mumbai WR, Vadodara, Ahmedabad, Mumbai CR, Bhusawal, Pune
    headquarters = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    zone = relationship("RailwayZone", back_populates="divisions")
    stations = relationship("Station", back_populates="division")


class Station(Base):
    __tablename__ = "stations"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(10), unique=True, nullable=False, index=True) # MMCT, BVI, ST, BRC, ADI, CSMT, DR, KYN, PUNE
    name = Column(String(100), nullable=False, index=True)
    zone_id = Column(Integer, ForeignKey("railway_zones.id"), nullable=True)
    division_id = Column(Integer, ForeignKey("railway_divisions.id"), nullable=True)
    state = Column(String(50), nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    number_of_platforms = Column(Integer, default=2)
    number_of_tracks = Column(Integer, default=2)
    loop_lines = Column(Integer, default=1)
    category = Column(String(20), default="NSG-2") # NSG-1, NSG-2, NSG-3, Junction, Terminal, Halt
    electrification = Column(String(20), default="25kV AC")
    is_junction = Column(Boolean, default=False)
    verified = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    zone = relationship("RailwayZone", back_populates="stations")
    division = relationship("RailwayDivision", back_populates="stations")
    corridor_stations = relationship("CorridorStation", back_populates="station")
    train_stops = relationship("TrainStop", back_populates="station")
    yard_events = relationship("StationYardEvent", back_populates="station")


class Corridor(Base):
    __tablename__ = "corridors"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True) # MMCT-ADI, MMCT-ST, BSL-NK, NK-CSMT, CSMT-PUNE
    name = Column(String(150), nullable=False) # Mumbai Central – Ahmedabad
    zone_id = Column(Integer, ForeignKey("railway_zones.id"), nullable=True)
    origin_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    destination_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    total_distance_km = Column(Float, nullable=False)
    line_type = Column(String(50), default="Double / Quadruple Broad Gauge") # Double, Quadruple, Single
    max_permissible_speed = Column(Integer, default=130) # km/h, e.g. 130 or 160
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


class Train(Base):
    __tablename__ = "trains"

    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(20), unique=True, nullable=False, index=True) # e.g. 20901, 12009, 12951
    train_name = Column(String(100), nullable=False, index=True) # Vande Bharat Express, Mumbai Rajdhani
    train_category = Column(String(50), nullable=False) # Vande Bharat, Rajdhani, Shatabdi, Superfast, Mail/Express, Passenger, Freight
    origin_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    destination_station_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    operating_days = Column(String(20), default="1111111") # Mon-Sun: 1 for run, 0 for off
    scheduled_speed_kmh = Column(Float, default=95.0)
    max_speed_kmh = Column(Integer, default=130)
    rake_type = Column(String(50), default="LHB") # LHB, ICF, Trainset-18, Freight
    total_distance_km = Column(Float, default=0.0)
    return_train_number = Column(String(20), nullable=True) # e.g. 20902
    priority = Column(Integer, default=3) # 1 highest (Vande Bharat/Rajdhani), 5 lowest (Freight)
    created_at = Column(DateTime, default=datetime.utcnow)

    origin_station = relationship("Station", foreign_keys=[origin_station_id])
    destination_station = relationship("Station", foreign_keys=[destination_station_id])
    stops = relationship("TrainStop", back_populates="train", order_by="TrainStop.sequence_number", cascade="all, delete-orphan")
    movements = relationship("TrainMovement", back_populates="train")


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
    distance_km = Column(Float, default=0.0)
    day_count = Column(Integer, default=1)
    platform_number = Column(String(10), default="1")
    is_through_pass = Column(Boolean, default=False) # true if train speeds past without halt

    train = relationship("Train", back_populates="stops")
    station = relationship("Station", back_populates="train_stops")

    __table_args__ = (
        Index("idx_train_stop_seq", "train_id", "sequence_number", unique=True),
    )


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
    movement_date = Column(String(10), default="2026-11-16")
    movement_status = Column(String(30), default="On Time") # On Time, Delayed, Regulated, Cancelled
    data_source_id = Column(Integer, ForeignKey("data_sources.id"), nullable=True)
    confidence_score = Column(Float, default=1.0) # 0.0 to 1.0

    train = relationship("Train", back_populates="movements")
    from_station = relationship("Station", foreign_keys=[section_from_station_id])
    to_station = relationship("Station", foreign_keys=[section_to_station_id])


class CrossingEvent(Base):
    __tablename__ = "crossing_events"

    id = Column(Integer, primary_key=True, index=True)
    corridor_id = Column(Integer, ForeignKey("corridors.id", ondelete="CASCADE"), nullable=False, index=True)
    train1_id = Column(Integer, ForeignKey("trains.id"), nullable=False, index=True)
    train2_id = Column(Integer, ForeignKey("trains.id"), nullable=False, index=True)
    station_id = Column(Integer, ForeignKey("stations.id"), nullable=True) # Exact station if crossing at halt
    section_from_station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    section_to_station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    event_date = Column(String(10), default="2026-11-16")
    scheduled_crossing_time = Column(String(10), nullable=False)
    actual_crossing_time = Column(String(10), nullable=True)
    train1_direction = Column(String(10), default="DOWN")
    train2_direction = Column(String(10), default="UP")
    train1_scheduled_arr = Column(String(10), nullable=True)
    train1_scheduled_dep = Column(String(10), nullable=True)
    train2_scheduled_arr = Column(String(10), nullable=True)
    train2_scheduled_dep = Column(String(10), nullable=True)
    verification_status = Column(String(30), default="Predicted") # Verified, Predicted, Simulated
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
    event_date = Column(String(10), default="2026-11-16")
    scheduled_overtake_time = Column(String(10), nullable=False)
    actual_overtake_time = Column(String(10), nullable=True)
    direction = Column(String(10), default="DOWN")
    scheduled_time_diff_min = Column(Integer, default=5)
    overtaken_halt_minutes = Column(Integer, default=15)
    verification_status = Column(String(30), default="Predicted") # Verified, Predicted, Simulated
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
    event_date = Column(String(10), default="2026-11-16")
    shunting_details = Column(String(200), nullable=True) # e.g. "Loco reversal WAP-7 #30415", "Wagon rake placement"
    status = Column(String(30), default="Completed")
    verification_status = Column(String(30), default="Verified") # Verified, Simulated, Manual
    data_source_id = Column(Integer, ForeignKey("data_sources.id"), nullable=True)

    station = relationship("Station", back_populates="yard_events")
    train = relationship("Train")


class TrafficRecord(Base):
    __tablename__ = "traffic_records"

    id = Column(Integer, primary_key=True, index=True)
    corridor_id = Column(Integer, ForeignKey("corridors.id", ondelete="CASCADE"), nullable=False, index=True)
    station_id = Column(Integer, ForeignKey("stations.id"), nullable=True)
    record_date = Column(String(10), default="2026-11-16")
    hour_of_day = Column(Integer, nullable=False) # 0 to 23
    total_trains = Column(Integer, default=0)
    passenger_trains = Column(Integer, default=0)
    freight_trains = Column(Integer, default=0)
    average_speed_kmh = Column(Float, default=75.0)
    congestion_index = Column(Float, default=0.45) # 0.0 (empty) to 1.0 (saturation)
    verification_status = Column(String(30), default="Verified")


class DataSource(Base):
    __tablename__ = "data_sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False) # e.g. FOIS, COA (Control Office Application), NTES, Timetable Master 2026, Field Sensor
    source_type = Column(String(50), default="Railway Internal") # API, CSV Import, Database Feed, Sensor
    description = Column(String(250), nullable=True)
    reliability_score = Column(Float, default=0.98)
    is_authorized = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)
    role = Column(String(30), default="Traffic Controller") # Traffic Controller, Section Engineer, Chief Controller, Analyst, Admin
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False) # CREATE_CORRIDOR, RUN_SIMULATION, VERIFY_EVENT, IMPORT_CSV
    entity_type = Column(String(50), nullable=False) # Corridor, Train, CrossingEvent, OvertakingEvent
    entity_id = Column(String(50), nullable=True)
    details = Column(Text, nullable=True)
    ip_address = Column(String(50), default="127.0.0.1")
    timestamp = Column(DateTime, default=datetime.utcnow)
