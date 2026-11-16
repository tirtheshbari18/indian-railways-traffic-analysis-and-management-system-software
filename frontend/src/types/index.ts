export interface RailwayZone {
  id: number;
  code: string;
  name: string;
}

export interface RailwayDivision {
  id: number;
  code: string;
  name: string;
  zone_id: number;
}

export interface Station {
  id: number;
  code: string;
  name: string;
  zone_id?: number;
  division_id?: number;
  state?: string;
  latitude: number;
  longitude: number;
  number_of_platforms: number;
  number_of_tracks: number;
  loop_lines: number;
  category: string;
  electrification: string;
  is_junction: boolean;
  verified: boolean;
  zone_code?: string;
  division_code?: string;
}

export interface CorridorStation {
  id: number;
  corridor_id: number;
  station_id: number;
  sequence_number: number;
  distance_from_origin_km: number;
  inter_station_distance_km: number;
  speed_limit_kmh: number;
  tracks_count: number;
  station?: Station;
}

export interface Corridor {
  id: number;
  code: string;
  name: string;
  zone_id?: number;
  origin_station_id: number;
  destination_station_id: number;
  origin_station_code?: string;
  origin_station_name?: string;
  destination_station_code?: string;
  destination_station_name?: string;
  total_distance_km: number;
  line_type: string;
  max_permissible_speed: number;
  description?: string;
  corridor_stations?: CorridorStation[];
}

export interface TrainStop {
  id?: number;
  train_id?: number;
  station_id: number;
  sequence_number: number;
  arrival_time?: string | null;
  departure_time?: string | null;
  halt_duration_minutes: number;
  distance_km?: number;
  day_count?: number;
  platform_number?: string;
  is_through_pass?: boolean;
  station_code?: string;
  station_name?: string;
}

export interface Train {
  id: number;
  train_number: string;
  train_name: string;
  train_category: string;
  origin_station_id: number;
  destination_station_id: number;
  origin_code?: string;
  origin_name?: string;
  destination_code?: string;
  destination_name?: string;
  operating_days: string;
  scheduled_speed_kmh: number;
  max_speed_kmh: number;
  rake_type: string;
  total_distance_km: number;
  return_train_number?: string;
  priority: number;
  stops?: TrainStop[];
}

export interface CrossingEvent {
  id: number;
  corridor_id: number;
  corridor_name?: string;
  train1_id: number;
  train1_number?: string;
  train1_name?: string;
  train1_category?: string;
  train1_direction: string;
  train2_id: number;
  train2_number?: string;
  train2_name?: string;
  train2_category?: string;
  train2_direction: string;
  station_id?: number | null;
  section_from_station_id?: number | null;
  section_to_station_id?: number | null;
  location_name?: string;
  event_date: string;
  scheduled_crossing_time: string;
  actual_crossing_time?: string | null;
  train1_scheduled_arr?: string | null;
  train1_scheduled_dep?: string | null;
  train2_scheduled_arr?: string | null;
  train2_scheduled_dep?: string | null;
  verification_status: string;
  confidence_score: number;
  source_name?: string;
  notes?: string;
}

export interface OvertakingEvent {
  id: number;
  corridor_id: number;
  corridor_name?: string;
  overtaking_train_id: number;
  overtaking_train_number?: string;
  overtaking_train_name?: string;
  overtaking_category?: string;
  overtaken_train_id: number;
  overtaken_train_number?: string;
  overtaken_train_name?: string;
  overtaken_category?: string;
  station_id?: number | null;
  section_from_station_id?: number | null;
  section_to_station_id?: number | null;
  location_name?: string;
  event_date: string;
  scheduled_overtake_time: string;
  actual_overtake_time?: string | null;
  direction: string;
  scheduled_time_diff_min: number;
  overtaken_halt_minutes: number;
  verification_status: string;
  confidence_score: number;
  source_name?: string;
  notes?: string;
}

export interface StationYardEvent {
  id: number;
  station_id: number;
  station_code?: string;
  station_name?: string;
  train_id?: number | null;
  train_number?: string | null;
  train_name?: string | null;
  event_category: string;
  track_number: string;
  entry_time: string;
  exit_time: string;
  duration_minutes: number;
  event_date: string;
  shunting_details?: string | null;
  status: string;
  verification_status: string;
}

export interface IntermediateStationItem {
  sequence: number;
  station_id: number;
  station_code: string;
  station_name: string;
  distance_from_origin: number;
  distance_from_previous: number;
  platforms: number;
  loop_lines: number;
  trains_stopping_count: number;
  trains_passing_count: number;
  stopping_trains: any[];
  passing_trains: any[];
  yard_records_count: number;
  crossing_count: number;
  overtaking_count: number;
}

export interface IntermediateSectionAnalysis {
  corridor_id: number;
  corridor_name: string;
  from_station_code: string;
  from_station_name: string;
  to_station_code: string;
  to_station_name: string;
  total_distance_km: number;
  intermediate_stations_count: number;
  intermediate_stations: IntermediateStationItem[];
  total_trains_through_section: number;
  crossing_events_in_section: CrossingEvent[];
  overtaking_events_in_section: OvertakingEvent[];
  yard_events_in_section: StationYardEvent[];
}

export interface DashboardStats {
  total_trains_registered: number;
  total_railway_stations: number;
  total_railway_corridors: number;
  daily_train_movements: number;
  crossing_events_count: number;
  overtaking_events_count: number;
  overtaken_train_events_count: number;
  station_yard_traffic_records: number;
  data_verification_summary: Record<string, number>;
  train_category_distribution: Record<string, number>;
  corridor_traffic_summary: any[];
}

export interface ActiveTrainPosition {
  train_id: number;
  train_number: string;
  train_name: string;
  category: string;
  direction: string;
  corridor_id: number;
  corridor_code: string;
  latitude: number;
  longitude: number;
  status: string;
  current_station: string;
  next_station: string;
  current_speed_kmh: number;
  bearing: number;
  is_halted: boolean;
  verification_status: string;
}
