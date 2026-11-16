-- ==============================================================================
-- INDIAN RAILWAYS TRAFFIC ANALYSIS & MANAGEMENT PLATFORM
-- PostgreSQL Database Initialization Schema (16 Required Tables)
-- ==============================================================================

-- 1. Railway Zones
CREATE TABLE IF NOT EXISTS railway_zones (
    id SERIAL PRIMARY KEY,
    code VARCHAR(10) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    headquarters VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_railway_zones_code ON railway_zones(code);

-- 2. Railway Divisions
CREATE TABLE IF NOT EXISTS railway_divisions (
    id SERIAL PRIMARY KEY,
    zone_id INTEGER NOT NULL REFERENCES railway_zones(id) ON DELETE CASCADE,
    code VARCHAR(10) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    headquarters VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_railway_divisions_code ON railway_divisions(code);

-- 3. Stations
CREATE TABLE IF NOT EXISTS stations (
    id SERIAL PRIMARY KEY,
    code VARCHAR(10) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    zone_id INTEGER REFERENCES railway_zones(id),
    division_id INTEGER REFERENCES railway_divisions(id),
    state VARCHAR(50),
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    number_of_platforms INTEGER DEFAULT 2,
    number_of_tracks INTEGER DEFAULT 2,
    loop_lines INTEGER DEFAULT 1,
    category VARCHAR(20) DEFAULT 'NSG-2',
    electrification VARCHAR(20) DEFAULT '25kV AC',
    is_junction BOOLEAN DEFAULT FALSE,
    verified BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_stations_code ON stations(code);
CREATE INDEX IF NOT EXISTS idx_stations_name ON stations(name);

-- 4. Corridors
CREATE TABLE IF NOT EXISTS corridors (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(150) NOT NULL,
    zone_id INTEGER REFERENCES railway_zones(id),
    origin_station_id INTEGER NOT NULL REFERENCES stations(id),
    destination_station_id INTEGER NOT NULL REFERENCES stations(id),
    total_distance_km DOUBLE PRECISION NOT NULL,
    line_type VARCHAR(100) DEFAULT 'Double / Quadruple Broad Gauge',
    max_permissible_speed INTEGER DEFAULT 130,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_corridors_code ON corridors(code);

-- 5. Corridor Stations
CREATE TABLE IF NOT EXISTS corridor_stations (
    id SERIAL PRIMARY KEY,
    corridor_id INTEGER NOT NULL REFERENCES corridors(id) ON DELETE CASCADE,
    station_id INTEGER NOT NULL REFERENCES stations(id) ON DELETE CASCADE,
    sequence_number INTEGER NOT NULL,
    distance_from_origin_km DOUBLE PRECISION NOT NULL,
    inter_station_distance_km DOUBLE PRECISION DEFAULT 0.0,
    speed_limit_kmh INTEGER DEFAULT 130,
    tracks_count INTEGER DEFAULT 2,
    CONSTRAINT uq_corridor_sequence UNIQUE (corridor_id, sequence_number)
);
CREATE INDEX IF NOT EXISTS idx_corridor_stations_corridor ON corridor_stations(corridor_id);
CREATE INDEX IF NOT EXISTS idx_corridor_stations_station ON corridor_stations(station_id);

-- 6. Data Sources
CREATE TABLE IF NOT EXISTS data_sources (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    source_type VARCHAR(50) DEFAULT 'Railway Internal',
    description VARCHAR(250),
    reliability_score DOUBLE PRECISION DEFAULT 0.98,
    is_authorized BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 7. Trains
CREATE TABLE IF NOT EXISTS trains (
    id SERIAL PRIMARY KEY,
    train_number VARCHAR(20) UNIQUE NOT NULL,
    train_name VARCHAR(100) NOT NULL,
    train_category VARCHAR(50) NOT NULL,
    origin_station_id INTEGER NOT NULL REFERENCES stations(id),
    destination_station_id INTEGER NOT NULL REFERENCES stations(id),
    operating_days VARCHAR(20) DEFAULT '1111111',
    scheduled_speed_kmh DOUBLE PRECISION DEFAULT 95.0,
    max_speed_kmh INTEGER DEFAULT 130,
    rake_type VARCHAR(50) DEFAULT 'LHB',
    total_distance_km DOUBLE PRECISION DEFAULT 0.0,
    return_train_number VARCHAR(20),
    priority INTEGER DEFAULT 3,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_trains_number ON trains(train_number);
CREATE INDEX IF NOT EXISTS idx_trains_name ON trains(train_name);

-- 8. Train Routes
CREATE TABLE IF NOT EXISTS train_routes (
    id SERIAL PRIMARY KEY,
    train_id INTEGER NOT NULL REFERENCES trains(id) ON DELETE CASCADE,
    corridor_id INTEGER NOT NULL REFERENCES corridors(id) ON DELETE CASCADE,
    direction VARCHAR(10) NOT NULL,
    variant_name VARCHAR(50) DEFAULT 'Standard Main Line',
    is_primary BOOLEAN DEFAULT TRUE
);
CREATE INDEX IF NOT EXISTS idx_train_routes_train ON train_routes(train_id);
CREATE INDEX IF NOT EXISTS idx_train_routes_corridor ON train_routes(corridor_id);

-- 9. Train Stops
CREATE TABLE IF NOT EXISTS train_stops (
    id SERIAL PRIMARY KEY,
    train_id INTEGER NOT NULL REFERENCES trains(id) ON DELETE CASCADE,
    station_id INTEGER NOT NULL REFERENCES stations(id) ON DELETE CASCADE,
    sequence_number INTEGER NOT NULL,
    arrival_time VARCHAR(10),
    departure_time VARCHAR(10),
    halt_duration_minutes INTEGER DEFAULT 0,
    distance_km DOUBLE PRECISION DEFAULT 0.0,
    day_count INTEGER DEFAULT 1,
    platform_number VARCHAR(10) DEFAULT '1',
    is_through_pass BOOLEAN DEFAULT FALSE,
    CONSTRAINT uq_train_stop_seq UNIQUE (train_id, sequence_number)
);
CREATE INDEX IF NOT EXISTS idx_train_stops_train ON train_stops(train_id);
CREATE INDEX IF NOT EXISTS idx_train_stops_station ON train_stops(station_id);

-- 10. Train Movements
CREATE TABLE IF NOT EXISTS train_movements (
    id SERIAL PRIMARY KEY,
    train_id INTEGER NOT NULL REFERENCES trains(id) ON DELETE CASCADE,
    corridor_id INTEGER NOT NULL REFERENCES corridors(id) ON DELETE CASCADE,
    section_from_station_id INTEGER NOT NULL REFERENCES stations(id),
    section_to_station_id INTEGER NOT NULL REFERENCES stations(id),
    scheduled_entry_time VARCHAR(10) NOT NULL,
    scheduled_exit_time VARCHAR(10) NOT NULL,
    actual_entry_time VARCHAR(10),
    actual_exit_time VARCHAR(10),
    movement_date VARCHAR(10) DEFAULT '2026-11-16',
    movement_status VARCHAR(30) DEFAULT 'On Time',
    data_source_id INTEGER REFERENCES data_sources(id),
    confidence_score DOUBLE PRECISION DEFAULT 1.0
);
CREATE INDEX IF NOT EXISTS idx_train_movements_train ON train_movements(train_id);
CREATE INDEX IF NOT EXISTS idx_train_movements_corridor ON train_movements(corridor_id);

-- 11. Crossing Events
CREATE TABLE IF NOT EXISTS crossing_events (
    id SERIAL PRIMARY KEY,
    corridor_id INTEGER NOT NULL REFERENCES corridors(id) ON DELETE CASCADE,
    train1_id INTEGER NOT NULL REFERENCES trains(id),
    train2_id INTEGER NOT NULL REFERENCES trains(id),
    station_id INTEGER REFERENCES stations(id),
    section_from_station_id INTEGER REFERENCES stations(id),
    section_to_station_id INTEGER REFERENCES stations(id),
    event_date VARCHAR(10) DEFAULT '2026-11-16',
    scheduled_crossing_time VARCHAR(10) NOT NULL,
    actual_crossing_time VARCHAR(10),
    train1_direction VARCHAR(10) DEFAULT 'DOWN',
    train2_direction VARCHAR(10) DEFAULT 'UP',
    train1_scheduled_arr VARCHAR(10),
    train1_scheduled_dep VARCHAR(10),
    train2_scheduled_arr VARCHAR(10),
    train2_scheduled_dep VARCHAR(10),
    verification_status VARCHAR(30) DEFAULT 'Predicted',
    confidence_score DOUBLE PRECISION DEFAULT 0.95,
    data_source_id INTEGER REFERENCES data_sources(id),
    notes TEXT
);
CREATE INDEX IF NOT EXISTS idx_crossing_corridor ON crossing_events(corridor_id);
CREATE INDEX IF NOT EXISTS idx_crossing_trains ON crossing_events(train1_id, train2_id);

-- 12. Overtaking Events
CREATE TABLE IF NOT EXISTS overtaking_events (
    id SERIAL PRIMARY KEY,
    corridor_id INTEGER NOT NULL REFERENCES corridors(id) ON DELETE CASCADE,
    overtaking_train_id INTEGER NOT NULL REFERENCES trains(id),
    overtaken_train_id INTEGER NOT NULL REFERENCES trains(id),
    station_id INTEGER REFERENCES stations(id),
    section_from_station_id INTEGER REFERENCES stations(id),
    section_to_station_id INTEGER REFERENCES stations(id),
    event_date VARCHAR(10) DEFAULT '2026-11-16',
    scheduled_overtake_time VARCHAR(10) NOT NULL,
    actual_overtake_time VARCHAR(10),
    direction VARCHAR(10) DEFAULT 'DOWN',
    scheduled_time_diff_min INTEGER DEFAULT 5,
    overtaken_halt_minutes INTEGER DEFAULT 15,
    verification_status VARCHAR(30) DEFAULT 'Predicted',
    confidence_score DOUBLE PRECISION DEFAULT 0.92,
    data_source_id INTEGER REFERENCES data_sources(id),
    notes TEXT
);
CREATE INDEX IF NOT EXISTS idx_overtaking_corridor ON overtaking_events(corridor_id);
CREATE INDEX IF NOT EXISTS idx_overtaking_trains ON overtaking_events(overtaking_train_id, overtaken_train_id);

-- 13. Station Yard Events
CREATE TABLE IF NOT EXISTS station_yard_events (
    id SERIAL PRIMARY KEY,
    station_id INTEGER NOT NULL REFERENCES stations(id) ON DELETE CASCADE,
    train_id INTEGER REFERENCES trains(id),
    event_category VARCHAR(50) NOT NULL,
    track_number VARCHAR(20) DEFAULT 'PF-1',
    entry_time VARCHAR(10) NOT NULL,
    exit_time VARCHAR(10) NOT NULL,
    duration_minutes INTEGER DEFAULT 10,
    event_date VARCHAR(10) DEFAULT '2026-11-16',
    shunting_details VARCHAR(200),
    status VARCHAR(30) DEFAULT 'Completed',
    verification_status VARCHAR(30) DEFAULT 'Verified',
    data_source_id INTEGER REFERENCES data_sources(id)
);
CREATE INDEX IF NOT EXISTS idx_yard_station ON station_yard_events(station_id);
CREATE INDEX IF NOT EXISTS idx_yard_category ON station_yard_events(event_category);

-- 14. Traffic Records
CREATE TABLE IF NOT EXISTS traffic_records (
    id SERIAL PRIMARY KEY,
    corridor_id INTEGER NOT NULL REFERENCES corridors(id) ON DELETE CASCADE,
    station_id INTEGER REFERENCES stations(id),
    record_date VARCHAR(10) DEFAULT '2026-11-16',
    hour_of_day INTEGER NOT NULL,
    total_trains INTEGER DEFAULT 0,
    passenger_trains INTEGER DEFAULT 0,
    freight_trains INTEGER DEFAULT 0,
    average_speed_kmh DOUBLE PRECISION DEFAULT 75.0,
    congestion_index DOUBLE PRECISION DEFAULT 0.45,
    verification_status VARCHAR(30) DEFAULT 'Verified'
);
CREATE INDEX IF NOT EXISTS idx_traffic_corridor ON traffic_records(corridor_id);
CREATE INDEX IF NOT EXISTS idx_traffic_hour ON traffic_records(hour_of_day);

-- 15. Users
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(200) NOT NULL,
    role VARCHAR(30) DEFAULT 'Traffic Controller',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);

-- 16. Audit Logs
CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id VARCHAR(50),
    details TEXT,
    ip_address VARCHAR(50) DEFAULT '127.0.0.1',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON audit_logs(timestamp);
