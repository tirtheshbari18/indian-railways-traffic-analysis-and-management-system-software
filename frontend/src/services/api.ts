import {
  DashboardStats, RailwayZone, RailwayDivision, Corridor, Station,
  Train, CrossingEvent, OvertakingEvent, StationYardEvent,
  IntermediateSectionAnalysis, ActiveTrainPosition
} from '../types';

const API_BASE = '/api/v1';

async function request<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  const response = await fetch(url, options);
  if (!response.ok) {
    const errorText = await response.text();
    let message = `API Error ${response.status}: ${response.statusText}`;
    try {
      const parsed = JSON.parse(errorText);
      if (parsed.detail) message = parsed.detail;
    } catch {
      if (errorText) message = errorText;
    }
    throw new Error(message);
  }
  return response.json();
}

export const api = {
  // Dashboard
  getDashboardStats: (params?: { zone_id?: number; division_id?: number; corridor_id?: number }) => {
    const q = new URLSearchParams();
    if (params?.zone_id) q.set('zone_id', params.zone_id.toString());
    if (params?.division_id) q.set('division_id', params.division_id.toString());
    if (params?.corridor_id) q.set('corridor_id', params.corridor_id.toString());
    return request<DashboardStats>(`/dashboard/stats?${q.toString()}`);
  },
  getDashboardFilters: () => {
    return request<{ zones: RailwayZone[]; divisions: RailwayDivision[]; corridors: Corridor[] }>('/dashboard/filters');
  },

  // Corridors
  getCorridors: (zone_id?: number) => {
    const q = zone_id ? `?zone_id=${zone_id}` : '';
    return request<Corridor[]>(`/corridors${q}`);
  },
  getCorridor: (id: number) => {
    return request<Corridor>(`/corridors/${id}`);
  },
  createCorridor: (data: any) => {
    return request<Corridor>('/corridors', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
  },
  updateCorridor: (id: number, data: any) => {
    return request<Corridor>(`/corridors/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
  },
  addStationToCorridor: (corridor_id: number, station_id: number, sequence_number: number, distance_km: number) => {
    const q = new URLSearchParams({
      station_id: station_id.toString(),
      sequence_number: sequence_number.toString(),
      distance_from_origin_km: distance_km.toString()
    });
    return request<{ message: string }>(`/corridors/${corridor_id}/stations?${q.toString()}`, {
      method: 'POST'
    });
  },

  // Stations
  getStations: (params?: { zone_id?: number; division_id?: number; search?: string }) => {
    const q = new URLSearchParams();
    if (params?.zone_id) q.set('zone_id', params.zone_id.toString());
    if (params?.division_id) q.set('division_id', params.division_id.toString());
    if (params?.search) q.set('search', params.search);
    return request<Station[]>(`/stations?${q.toString()}`);
  },
  createStation: (data: any) => {
    return request<Station>('/stations', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
  },

  // Trains
  getTrains: (params?: { category?: string; search?: string }) => {
    const q = new URLSearchParams();
    if (params?.category) q.set('category', params.category);
    if (params?.search) q.set('search', params.search);
    return request<Train[]>(`/trains?${q.toString()}`);
  },
  getTrain: (id: number) => {
    return request<Train>(`/trains/${id}`);
  },
  createTrain: (data: any) => {
    return request<Train>('/trains', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
  },

  // Crossing
  getCrossingEvents: (params?: { corridor_id?: number; verification_status?: string; train_number?: string }) => {
    const q = new URLSearchParams();
    if (params?.corridor_id) q.set('corridor_id', params.corridor_id.toString());
    if (params?.verification_status) q.set('verification_status', params.verification_status);
    if (params?.train_number) q.set('train_number', params.train_number);
    return request<CrossingEvent[]>(`/crossing-events?${q.toString()}`);
  },
  runCrossingEngine: (corridor_id: number) => {
    return request<{ message: string; events_detected_count: number }>(`/crossing-events/run-engine?corridor_id=${corridor_id}`, {
      method: 'POST'
    });
  },

  // Overtaking
  getOvertakingEvents: (params?: { corridor_id?: number; category?: string; train_number?: string; weekday?: number }) => {
    const q = new URLSearchParams();
    if (params?.corridor_id) q.set('corridor_id', params.corridor_id.toString());
    if (params?.category) q.set('category', params.category);
    if (params?.train_number) q.set('train_number', params.train_number);
    if (params?.weekday !== undefined) q.set('weekday', params.weekday.toString());
    return request<OvertakingEvent[]>(`/overtaking-events?${q.toString()}`);
  },
  runOvertakingEngine: (corridor_id: number) => {
    return request<{ message: string; events_detected_count: number }>(`/overtaking-events/run-engine?corridor_id=${corridor_id}`, {
      method: 'POST'
    });
  },

  // Yard
  getYardCategories: () => {
    return request<{ categories: string[] }>('/yard-events/categories');
  },
  getYardEvents: (params?: { station_id?: number; event_category?: string; track_number?: string }) => {
    const q = new URLSearchParams();
    if (params?.station_id) q.set('station_id', params.station_id.toString());
    if (params?.event_category) q.set('event_category', params.event_category);
    if (params?.track_number) q.set('track_number', params.track_number);
    return request<StationYardEvent[]>(`/yard-events?${q.toString()}`);
  },
  createYardEvent: (data: any) => {
    return request<StationYardEvent>('/yard-events', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
  },

  // Intermediate
  getIntermediateAnalysis: (corridor_id: number, from_station_id: number, to_station_id: number) => {
    const q = new URLSearchParams({
      corridor_id: corridor_id.toString(),
      from_station_id: from_station_id.toString(),
      to_station_id: to_station_id.toString()
    });
    return request<IntermediateSectionAnalysis>(`/intermediate-analysis?${q.toString()}`);
  },

  // Timeline
  getCorridorTimeline: (corridor_id: number, params?: { train_number?: string; category?: string; weekday?: number; event_type?: string }) => {
    const q = new URLSearchParams();
    if (params?.train_number) q.set('train_number', params.train_number);
    if (params?.category) q.set('category', params.category);
    if (params?.weekday !== undefined) q.set('weekday', params.weekday.toString());
    if (params?.event_type) q.set('event_type', params.event_type);
    return request<any>(`/timeline/corridor/${corridor_id}?${q.toString()}`);
  },

  // Map
  getNetworkMap: (corridor_id?: number) => {
    const q = corridor_id ? `?corridor_id=${corridor_id}` : '';
    return request<{ corridors: any[]; unique_stations: Station[] }>(`/map/network${q}`);
  },
  getActiveTrainPositions: (minute_of_day: number, corridor_id?: number) => {
    const q = new URLSearchParams({ minute_of_day: minute_of_day.toString() });
    if (corridor_id) q.set('corridor_id', corridor_id.toString());
    return request<{ time_minute: number; time_str: string; active_trains_count: number; trains: ActiveTrainPosition[] }>(`/map/train-positions?${q.toString()}`);
  },

  // Advanced Analysis
  getCorridorCongestion: (corridor_id: number) => {
    return request<any>(`/analysis/corridor-congestion?corridor_id=${corridor_id}`);
  },
  getCategoryComparison: () => {
    return request<{ categories: any[] }>('/analysis/category-comparison');
  },
  getStationTrafficRanking: (limit: number = 10) => {
    return request<{ stations: any[] }>(`/analysis/station-traffic-ranking?limit=${limit}`);
  },
  getWeekdayDistribution: () => {
    return request<{ days: any[] }>('/analysis/weekday-distribution');
  },

  // Imports
  getDataSources: () => {
    return request<any[]>('/imports/sources');
  },
  importCsv: async (import_type: string, file: File, data_source_id?: number) => {
    const formData = new FormData();
    formData.append('import_type', import_type);
    formData.append('file', file);
    if (data_source_id) formData.append('data_source_id', data_source_id.toString());
    
    const response = await fetch(`${API_BASE}/imports/csv`, {
      method: 'POST',
      body: formData
    });
    if (!response.ok) {
      throw new Error(`Upload failed: ${await response.text()}`);
    }
    return response.json();
  }
};
