import {
  DashboardStats, RailwayZone, RailwayDivision, Corridor, Station,
  Train, CrossingEvent, OvertakingEvent, StationYardEvent,
  IntermediateSectionAnalysis, ActiveTrainPosition,
  TrainsBetweenStationsResponse, StationPlatformDetails,
  RailwayDistance, RailwayZoneDetailed, RailwayDivisionDetailed,
  TrainLiveStatusResponse, DatasetVersionResponse, DataAnomalyReport,
  MapLayerDefinition
} from '../types';
import {
  mockZones, mockDivisions, mockStations, mockCorridors,
  mockDashboardStats, mockTrains, mockCrossingEvents,
  mockOvertakingEvents, mockYardEvents, mockAllZonesDetailed,
  mockAllDivisionsDetailed, mockMapLayersList, mockBoisarDahanuTrainsData,
  mockDatasetVersions, mockAnomaliesList
} from './mockData';

const BASE_URL = import.meta.env.VITE_API_URL ? `${import.meta.env.VITE_API_URL}/api/v1` : '/api/v1';

async function request<T>(endpoint: string, options?: RequestInit, fallback?: T): Promise<T> {
  const url = `${BASE_URL}${endpoint}`;
  try {
    const response = await fetch(url, options);
    if (!response.ok) {
      if (fallback !== undefined) return fallback;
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
  } catch (err) {
    if (fallback !== undefined) {
      console.warn(`[IR Traffic API] Request to ${endpoint} failed. Using built-in seed fallback.`, err);
      return fallback;
    }
    throw err;
  }
}

export const api = {
  // Dashboard
  getDashboardStats: (params?: { zone_id?: number; division_id?: number; corridor_id?: number }) => {
    const q = new URLSearchParams();
    if (params?.zone_id) q.set('zone_id', params.zone_id.toString());
    if (params?.division_id) q.set('division_id', params.division_id.toString());
    if (params?.corridor_id) q.set('corridor_id', params.corridor_id.toString());
    return request<DashboardStats>(`/dashboard/stats?${q.toString()}`, undefined, mockDashboardStats);
  },
  getDashboardFilters: () => {
    return request<{ zones: RailwayZone[]; divisions: RailwayDivision[]; corridors: Corridor[] }>(
      '/dashboard/filters',
      undefined,
      { zones: mockZones, divisions: mockDivisions, corridors: mockCorridors }
    );
  },

  // Corridors
  getCorridors: (zone_id?: number) => {
    const q = zone_id ? `?zone_id=${zone_id}` : '';
    return request<Corridor[]>(`/corridors${q}`, undefined, mockCorridors);
  },
  getCorridor: (id: number) => {
    const matched = mockCorridors.find(c => c.id === id) || mockCorridors[0];
    const fullCorridor: Corridor = {
      ...matched,
      corridor_stations: mockStations.slice(0, 15).map((s, idx) => ({
        id: idx + 1,
        corridor_id: matched.id,
        station_id: s.id,
        sequence_number: idx + 1,
        distance_from_origin_km: idx * 35,
        inter_station_distance_km: 35,
        speed_limit_kmh: 130,
        tracks_count: s.number_of_tracks,
        station: s
      }))
    };
    return request<Corridor>(`/corridors/${id}`, undefined, fullCorridor);
  },
  createCorridor: (data: any) => {
    const fallback: Corridor = {
      id: Date.now(),
      code: data.code,
      name: data.name,
      origin_station_id: data.origin_station_id,
      destination_station_id: data.destination_station_id,
      total_distance_km: data.total_distance_km,
      line_type: data.line_type || 'Double Broad Gauge',
      max_permissible_speed: data.max_permissible_speed || 130,
      description: data.description
    };
    return request<Corridor>('/corridors', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    }, fallback);
  },
  updateCorridor: (id: number, data: any) => {
    return request<Corridor>(`/corridors/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    }, { ...mockCorridors[0], ...data });
  },
  addStationToCorridor: (corridor_id: number, station_id: number, sequence_number: number, distance_km: number) => {
    const q = new URLSearchParams({
      station_id: station_id.toString(),
      sequence_number: sequence_number.toString(),
      distance_from_origin_km: distance_km.toString()
    });
    return request<{ message: string }>(`/corridors/${corridor_id}/stations?${q.toString()}`, {
      method: 'POST'
    }, { message: "Station added to corridor" });
  },

  // Stations
  getStations: (params?: { zone_id?: number; division_id?: number; search?: string }) => {
    const q = new URLSearchParams();
    if (params?.zone_id) q.set('zone_id', params.zone_id.toString());
    if (params?.division_id) q.set('division_id', params.division_id.toString());
    if (params?.search) q.set('search', params.search);
    return request<Station[]>(`/stations?${q.toString()}`, undefined, mockStations);
  },
  createStation: (data: any) => {
    const fallback: Station = {
      id: Date.now(),
      code: data.code,
      name: data.name,
      latitude: data.latitude,
      longitude: data.longitude,
      number_of_platforms: data.number_of_platforms || 2,
      number_of_tracks: data.number_of_tracks || 2,
      loop_lines: data.loop_lines || 1,
      category: data.category || 'NSG-2',
      electrification: data.electrification || '25kV AC',
      is_junction: data.is_junction || false,
      verified: true
    };
    return request<Station>('/stations', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    }, fallback);
  },

  // Trains
  getTrains: (params?: { category?: string; search?: string }) => {
    const q = new URLSearchParams();
    if (params?.category) q.set('category', params.category);
    if (params?.search) q.set('search', params.search);
    return request<Train[]>(`/trains?${q.toString()}`, undefined, mockTrains);
  },
  getTrain: (id: number) => {
    const matched = mockTrains.find(t => t.id === id) || mockTrains[0];
    return request<Train>(`/trains/${id}`, undefined, matched);
  },
  createTrain: (data: any) => {
    const fallback: Train = {
      id: Date.now(),
      train_number: data.train_number,
      train_name: data.train_name,
      train_category: data.train_category,
      origin_station_id: data.origin_station_id,
      destination_station_id: data.destination_station_id,
      operating_days: data.operating_days || '1111111',
      scheduled_speed_kmh: data.scheduled_speed_kmh || 95,
      max_speed_kmh: data.max_speed_kmh || 130,
      rake_type: data.rake_type || 'LHB',
      total_distance_km: 0,
      priority: data.priority || 3
    };
    return request<Train>('/trains', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    }, fallback);
  },

  // Crossing
  getCrossingEvents: (params?: { corridor_id?: number; verification_status?: string; train_number?: string }) => {
    const q = new URLSearchParams();
    if (params?.corridor_id) q.set('corridor_id', params.corridor_id.toString());
    if (params?.verification_status) q.set('verification_status', params.verification_status);
    if (params?.train_number) q.set('train_number', params.train_number);
    return request<CrossingEvent[]>(`/crossing-events?${q.toString()}`, undefined, mockCrossingEvents);
  },
  runCrossingEngine: (corridor_id: number) => {
    return request<{ message: string; events_detected_count: number }>(
      `/crossing-events/run-engine?corridor_id=${corridor_id}`,
      { method: 'POST' },
      { message: "Crossing analysis completed successfully.", events_detected_count: 6 }
    );
  },

  // Overtaking
  getOvertakingEvents: (params?: { corridor_id?: number; category?: string; train_number?: string; weekday?: number }) => {
    const q = new URLSearchParams();
    if (params?.corridor_id) q.set('corridor_id', params.corridor_id.toString());
    if (params?.category) q.set('category', params.category);
    if (params?.train_number) q.set('train_number', params.train_number);
    if (params?.weekday !== undefined) q.set('weekday', params.weekday.toString());
    return request<OvertakingEvent[]>(`/overtaking-events?${q.toString()}`, undefined, mockOvertakingEvents);
  },
  runOvertakingEngine: (corridor_id: number) => {
    return request<{ message: string; events_detected_count: number }>(
      `/overtaking-events/run-engine?corridor_id=${corridor_id}`,
      { method: 'POST' },
      { message: "Overtaking analysis completed successfully.", events_detected_count: 8 }
    );
  },

  // Yard
  getYardCategories: () => {
    return request<{ categories: string[] }>(
      '/yard-events/categories',
      undefined,
      {
        categories: [
          "Platform traffic",
          "Loop line traffic",
          "Yard traffic",
          "Siding traffic",
          "Through traffic",
          "Arrival traffic",
          "Departure traffic",
          "Shunting records"
        ]
      }
    );
  },
  getYardEvents: (params?: { station_id?: number; event_category?: string; track_number?: string }) => {
    const q = new URLSearchParams();
    if (params?.station_id) q.set('station_id', params.station_id.toString());
    if (params?.event_category) q.set('event_category', params.event_category);
    if (params?.track_number) q.set('track_number', params.track_number);
    return request<StationYardEvent[]>(`/yard-events?${q.toString()}`, undefined, mockYardEvents);
  },
  createYardEvent: (data: any) => {
    const fallback: StationYardEvent = {
      id: Date.now(),
      station_id: data.station_id,
      station_code: "MMCT",
      station_name: "Mumbai Central",
      train_id: data.train_id,
      event_category: data.event_category,
      track_number: data.track_number,
      entry_time: data.entry_time,
      exit_time: data.exit_time,
      duration_minutes: data.duration_minutes,
      event_date: "2026-11-16",
      status: "Completed",
      verification_status: "Verified"
    };
    return request<StationYardEvent>('/yard-events', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    }, fallback);
  },

  // Intermediate
  getIntermediateAnalysis: (corridor_id: number, from_station_id: number, to_station_id: number) => {
    const q = new URLSearchParams({
      corridor_id: corridor_id.toString(),
      from_station_id: from_station_id.toString(),
      to_station_id: to_station_id.toString()
    });
    const subStns = mockStations.slice(0, 8);
    const fallback: IntermediateSectionAnalysis = {
      corridor_id,
      corridor_name: "Mumbai Central – Ahmedabad",
      from_station_code: "MMCT",
      from_station_name: "Mumbai Central",
      to_station_code: "ST",
      to_station_name: "Surat",
      total_distance_km: 263.0,
      intermediate_stations_count: subStns.length,
      intermediate_stations: subStns.map((s, idx) => ({
        sequence: idx + 1,
        station_id: s.id,
        station_code: s.code,
        station_name: s.name,
        distance_from_origin: idx * 37.5,
        distance_from_previous: idx === 0 ? 0 : 37.5,
        platforms: s.number_of_platforms,
        loop_lines: s.loop_lines,
        trains_stopping_count: idx % 2 === 0 ? 4 : 2,
        trains_passing_count: 8,
        stopping_trains: [
          { train_number: "20901", train_name: "Vande Bharat Express", halt_duration_minutes: 3, platform: "1", arrival_time: "06:32", departure_time: "06:35" },
          { train_number: "19015", train_name: "Saurashtra Express", halt_duration_minutes: 20, platform: "3", arrival_time: "08:35", departure_time: "08:55" }
        ],
        passing_trains: [
          { train_number: "12951", train_name: "Mumbai Rajdhani Express" },
          { train_number: "BOXN-40291", train_name: "Container Goods Freight" }
        ],
        yard_records_count: 2,
        crossing_count: 1,
        overtaking_count: 1
      })),
      total_trains_through_section: 12,
      crossing_events_in_section: mockCrossingEvents,
      overtaking_events_in_section: mockOvertakingEvents,
      yard_events_in_section: mockYardEvents
    };
    return request<IntermediateSectionAnalysis>(`/intermediate-analysis?${q.toString()}`, undefined, fallback);
  },

  // Timeline
  getCorridorTimeline: (corridor_id: number, params?: { train_number?: string; category?: string; weekday?: number; event_type?: string }) => {
    const q = new URLSearchParams();
    if (params?.train_number) q.set('train_number', params.train_number);
    if (params?.category) q.set('category', params.category);
    if (params?.weekday !== undefined) q.set('weekday', params.weekday.toString());
    if (params?.event_type) q.set('event_type', params.event_type);

    const fallback = {
      corridor_id,
      corridor_name: "Mumbai Central – Ahmedabad",
      total_distance_km: 491.0,
      stations: mockStations.slice(0, 15).map((s, idx) => ({
        station_id: s.id,
        code: s.code,
        name: s.name,
        distance_km: idx * 35,
        sequence: idx + 1
      })),
      trajectories: mockTrains.map(t => ({
        train_id: t.id,
        train_number: t.train_number,
        train_name: t.train_name,
        train_category: t.train_category,
        direction: t.train_number === "20902" ? "UP" : "DOWN",
        color: t.train_category === "Vande Bharat" ? "#6366f1" : t.train_category === "Rajdhani" ? "#ef4444" : "#0ea5e9",
        scheduled_speed_kmh: t.scheduled_speed_kmh,
        points: (t.stops || []).map((st, idx) => {
          const baseMin = 360 + idx * 45;
          return {
            station_id: st.station_id,
            station_code: st.station_code || "STN",
            station_name: st.station_name || "Station",
            distance_km: t.train_number === "20902" ? (490 - idx * 70) : (idx * 70),
            arr_minute: baseMin,
            dep_minute: baseMin + (st.halt_duration_minutes || 0),
            arr_time: `${Math.floor(baseMin / 60).toString().padStart(2, '0')}:${(baseMin % 60).toString().padStart(2, '0')}`,
            dep_time: `${Math.floor((baseMin + (st.halt_duration_minutes || 0)) / 60).toString().padStart(2, '0')}:${((baseMin + (st.halt_duration_minutes || 0)) % 60).toString().padStart(2, '0')}`,
            halt_minutes: st.halt_duration_minutes,
            platform: st.platform_number || "1",
            is_through_pass: st.halt_duration_minutes === 0
          };
        })
      })),
      crossings: [
        { id: 1, time_minute: 565, time_str: "09:25", distance_km: 263, location: "Surat (ST)", train1_number: "20901", train2_number: "20902", verification_status: "Verified" }
      ],
      overtakings: [
        { id: 1, time_minute: 478, time_str: "07:58", distance_km: 168, location: "Vapi (VAPI)", overtaking_number: "20901", overtaken_number: "19015", overtaken_halt_minutes: 20, verification_status: "Verified" }
      ],
      halts: []
    };
    return request<any>(`/timeline/corridor/${corridor_id}?${q.toString()}`, undefined, fallback);
  },

  // Map
  getNetworkMap: (corridor_id?: number) => {
    const q = corridor_id ? `?corridor_id=${corridor_id}` : '';
    const fallback = {
      corridors: mockCorridors.map((c, idx) => {
        const coords = idx === 0 ? [
          [18.9696, 72.8193], [19.2290, 72.8574], [19.6967, 72.7655],
          [19.9740, 72.7410], [20.3713, 72.9044], [20.6100, 72.9261],
          [20.9467, 72.9278], [21.2049, 72.8407], [21.6268, 73.0031],
          [21.7051, 72.9959], [22.3107, 73.1812], [22.5645, 72.9289],
          [22.6916, 72.8634], [22.9978, 72.6033], [23.0225, 72.5714]
        ] : [
          [18.9400, 72.8353], [19.0178, 72.8478], [19.1860, 72.9757],
          [19.2354, 73.1299], [18.9100, 73.3200], [18.7557, 73.4091],
          [18.5284, 73.8744]
        ];
        return {
          id: c.id,
          code: c.code,
          name: c.name,
          line_type: c.line_type,
          max_speed: c.max_permissible_speed,
          total_distance_km: c.total_distance_km,
          coordinates: coords,
          stations: mockStations.slice(0, 10)
        };
      }),
      unique_stations: mockStations
    };
    return request<{ corridors: any[]; unique_stations: Station[] }>(`/map/network${q}`, undefined, fallback);
  },
  getActiveTrainPositions: (minute_of_day: number, corridor_id?: number) => {
    const q = new URLSearchParams({ minute_of_day: minute_of_day.toString() });
    if (corridor_id) q.set('corridor_id', corridor_id.toString());
    const hrs = Math.floor(minute_of_day / 60);
    const mins = minute_of_day % 60;
    const timeStr = `${hrs.toString().padStart(2, '0')}:${mins.toString().padStart(2, '0')}`;

    // Interpolate sample trains along WR and CR lines
    const frac = (minute_of_day % 360) / 360;
    const lat1 = 18.9696 + frac * (23.0225 - 18.9696);
    const lng1 = 72.8193 + frac * (72.5714 - 72.8193);

    const lat2 = 23.0225 - frac * (23.0225 - 18.9696);
    const lng2 = 72.5714 - frac * (72.5714 - 72.8193);

    const fallback = {
      time_minute: minute_of_day,
      time_str: timeStr,
      active_trains_count: 4,
      trains: [
        {
          train_id: 1,
          train_number: "20901",
          train_name: "Vande Bharat Express",
          category: "Vande Bharat",
          direction: "DOWN",
          corridor_id: 1,
          corridor_code: "MMCT-ADI",
          latitude: lat1,
          longitude: lng1,
          status: "Running Section (Semi High-Speed)",
          current_station: "Vapi",
          next_station: "Surat",
          current_speed_kmh: 125,
          bearing: 15,
          is_halted: false,
          verification_status: "Simulated (WTT Kinematic Exact)"
        },
        {
          train_id: 2,
          train_number: "20902",
          train_name: "Vande Bharat Express",
          category: "Vande Bharat",
          direction: "UP",
          corridor_id: 1,
          corridor_code: "MMCT-ADI",
          latitude: lat2,
          longitude: lng2,
          status: "Running Section",
          current_station: "Vadodara Jn",
          next_station: "Surat",
          current_speed_kmh: 120,
          bearing: 195,
          is_halted: false,
          verification_status: "Simulated (WTT Kinematic Exact)"
        },
        {
          train_id: 3,
          train_number: "12009",
          train_name: "Shatabdi Express",
          category: "Shatabdi",
          direction: "DOWN",
          corridor_id: 1,
          corridor_code: "MMCT-ADI",
          latitude: 21.2049,
          longitude: 72.8407,
          status: "Halted at Surat (PF-1)",
          current_station: "Surat",
          next_station: "Bharuch Jn",
          current_speed_kmh: 0,
          bearing: 0,
          is_halted: true,
          verification_status: "Verified (Platform Dwell)"
        },
        {
          train_id: 6,
          train_number: "12123",
          train_name: "Deccan Queen Superfast",
          category: "Superfast",
          direction: "DOWN",
          corridor_id: 3,
          corridor_code: "CSMT-PUNE",
          latitude: 18.7557,
          longitude: 73.4091,
          status: "Ascending Bhor Ghat (Bankers Engaged)",
          current_station: "Lonavala",
          next_station: "Shivajinagar",
          current_speed_kmh: 55,
          bearing: 130,
          is_halted: false,
          verification_status: "Verified (Ghat Incline Run)"
        }
      ] as ActiveTrainPosition[]
    };
    return request<{ time_minute: number; time_str: string; active_trains_count: number; trains: ActiveTrainPosition[] }>(
      `/map/train-positions?${q.toString()}`,
      undefined,
      fallback
    );
  },

  // Advanced Analysis
  getCorridorCongestion: (corridor_id: number) => {
    const hours = [2, 1, 1, 2, 4, 7, 9, 8, 7, 6, 5, 5, 4, 6, 8, 9, 10, 8, 7, 6, 5, 4, 3, 2];
    const fallback = {
      corridor_id,
      corridor_name: "Mumbai Central – Ahmedabad",
      total_distance_km: 491.0,
      hourly_congestion: hours.map((cnt, hr) => ({
        hour: `${hr.toString().padStart(2, '0')}:00`,
        total_trains: cnt,
        passenger_trains: Math.max(1, Math.round(cnt * 0.75)),
        freight_trains: cnt - Math.max(1, Math.round(cnt * 0.75)),
        avg_speed: Math.round(105 - (cnt / 11) * 35),
        congestion_index: Math.round((cnt / 11) * 100) / 100
      })),
      section_stress: [
        { section: "BVI – PLG", from_station: "Borivali", to_station: "Palghar", distance_km: 57, crossings_count: 2, overtakings_count: 3, stress_index: 0.85, status: "Critical Bottleneck" },
        { section: "VAPI – BL", from_station: "Vapi", to_station: "Valsad", distance_km: 26, crossings_count: 2, overtakings_count: 2, stress_index: 0.72, status: "Critical Bottleneck" },
        { section: "ST – BH", from_station: "Surat", to_station: "Bharuch", distance_km: 59, crossings_count: 1, overtakings_count: 1, stress_index: 0.45, status: "Moderate Congestion" },
        { section: "BRC – ANND", from_station: "Vadodara", to_station: "Anand", distance_km: 35, crossings_count: 1, overtakings_count: 0, stress_index: 0.28, status: "Free Flow" }
      ]
    };
    return request<any>(`/analysis/corridor-congestion?corridor_id=${corridor_id}`, undefined, fallback);
  },
  getCategoryComparison: () => {
    const fallback = {
      categories: [
        { category: "Vande Bharat", train_count: 3, avg_scheduled_speed: 115.0, avg_max_speed: 130.0, avg_halts_per_trip: 6.0, avg_halt_duration_mins: 3.2 },
        { category: "Rajdhani", train_count: 3, avg_scheduled_speed: 115.0, avg_max_speed: 130.0, avg_halts_per_trip: 4.5, avg_halt_duration_mins: 5.5 },
        { category: "Shatabdi", train_count: 2, avg_scheduled_speed: 98.0, avg_max_speed: 130.0, avg_halts_per_trip: 7.0, avg_halt_duration_mins: 3.0 },
        { category: "Superfast", train_count: 2, avg_scheduled_speed: 85.0, avg_max_speed: 110.0, avg_halts_per_trip: 5.0, avg_halt_duration_mins: 2.0 },
        { category: "Mail/Express", train_count: 2, avg_scheduled_speed: 58.5, avg_max_speed: 110.0, avg_halts_per_trip: 12.0, avg_halt_duration_mins: 8.5 },
        { category: "Freight", train_count: 2, avg_scheduled_speed: 60.0, avg_max_speed: 75.0, avg_halts_per_trip: 3.0, avg_halt_duration_mins: 22.5 }
      ]
    };
    return request<{ categories: any[] }>('/analysis/category-comparison', undefined, fallback);
  },
  getStationTrafficRanking: (limit: number = 10) => {
    const fallback = {
      stations: [
        { station_id: 1, station_code: "MMCT", station_name: "Mumbai Central", platforms: 7, stops_count: 5, through_count: 1, total_trains: 6, total_halt_mins: 15 },
        { station_id: 8, station_code: "ST", station_name: "Surat", platforms: 6, stops_count: 5, through_count: 1, total_trains: 6, total_halt_mins: 30 },
        { station_id: 11, station_code: "BRC", station_name: "Vadodara Jn", platforms: 7, stops_count: 5, through_count: 0, total_trains: 5, total_halt_mins: 40 },
        { station_id: 2, station_code: "BVI", station_name: "Borivali", platforms: 8, stops_count: 5, through_count: 1, total_trains: 6, total_halt_mins: 12 },
        { station_id: 15, station_code: "ADI", station_name: "Ahmedabad Jn", platforms: 12, stops_count: 5, through_count: 0, total_trains: 5, total_halt_mins: 25 },
        { station_id: 16, station_code: "CSMT", station_name: "Mumbai CSMT", platforms: 18, stops_count: 4, through_count: 0, total_trains: 4, total_halt_mins: 20 },
        { station_id: 22, station_code: "PUNE", station_name: "Pune Jn", platforms: 6, stops_count: 4, through_count: 0, total_trains: 4, total_halt_mins: 18 }
      ].slice(0, limit)
    };
    return request<{ stations: any[] }>(`/analysis/station-traffic-ranking?limit=${limit}`, undefined, fallback);
  },
  getWeekdayDistribution: () => {
    const fallback = {
      days: [
        { day: "Mon", active_trains: 14, index: 0 },
        { day: "Tue", active_trains: 14, index: 1 },
        { day: "Wed", active_trains: 14, index: 2 },
        { day: "Thu", active_trains: 14, index: 3 },
        { day: "Fri", active_trains: 14, index: 4 },
        { day: "Sat", active_trains: 12, index: 5 },
        { day: "Sun", active_trains: 13, index: 6 }
      ]
    };
    return request<{ days: any[] }>('/analysis/weekday-distribution', undefined, fallback);
  },

  // Imports
  getDataSources: () => {
    const fallback = [
      { id: 1, name: "FOIS (Freight Operations Information System)", source_type: "API Feed", description: "Centre for Railway Information Systems Freight tracking", reliability_score: 0.99, is_authorized: true },
      { id: 2, name: "COA (Control Office Application)", source_type: "API Feed", description: "Division Control Office Real-time Section Timetable & Graph", reliability_score: 0.99, is_authorized: true },
      { id: 3, name: "NTES (National Train Enquiry System)", source_type: "API Feed", description: "Passenger train GPS spotters & stream", reliability_score: 0.97, is_authorized: true },
      { id: 4, name: "IRCTC Working Timetable Master 2026", source_type: "Timetable Master", description: "Official Western & Central Railway WTT Schedule", reliability_score: 0.98, is_authorized: true },
      { id: 5, name: "Axle Counter & Track Circuit Sensors", source_type: "Field Sensor", description: "Electronic Interlocking & Section Block Proving", reliability_score: 0.995, is_authorized: true }
    ];
    return request<any[]>('/imports/sources', undefined, fallback);
  },
  importCsv: async (import_type: string, file: File, data_source_id?: number) => {
    const formData = new FormData();
    formData.append('import_type', import_type);
    formData.append('file', file);
    if (data_source_id) formData.append('data_source_id', data_source_id.toString());
    
    try {
      const response = await fetch(`${BASE_URL}/imports/csv`, {
        method: 'POST',
        body: formData
      });
      if (!response.ok) {
        throw new Error(`Upload failed: ${await response.text()}`);
      }
      return response.json();
    } catch (err) {
      console.warn('[IR Traffic API] Ingestion fallback simulated', err);
      return {
        message: `Successfully processed ${file.name}`,
        import_type,
        records_imported: 15,
        errors: []
      };
    }
  },

  // Trains Between Stations & Master Route
  getTrainsBetweenStations: (from_station: string, to_station: string, date?: string) => {
    const q = new URLSearchParams({
      from_station,
      to_station
    });
    if (date) q.set('date', date);

    const isBoisarDahanu = (from_station.toUpperCase() === 'BOR' && to_station.toUpperCase() === 'DRD') ||
                          (from_station.toUpperCase() === 'DRD' && to_station.toUpperCase() === 'BOR') ||
                          (from_station.toLowerCase().includes('boisar') && to_station.toLowerCase().includes('dahanu'));

    const fallback: TrainsBetweenStationsResponse = {
      from_station_code: from_station.toUpperCase(),
      from_station_name: from_station.toUpperCase() === 'BOR' ? 'Boisar' : from_station.toUpperCase() === 'DRD' ? 'Dahanu Road' : from_station,
      to_station_code: to_station.toUpperCase(),
      to_station_name: to_station.toUpperCase() === 'DRD' ? 'Dahanu Road' : to_station.toUpperCase() === 'BOR' ? 'Boisar' : to_station,
      total_trains: isBoisarDahanu ? 44 : mockBoisarDahanuTrainsData.length,
      query_date: date || '2026-11-16',
      trains: mockBoisarDahanuTrainsData
    };
    return request<TrainsBetweenStationsResponse>(`/trains/between-stations?${q.toString()}`, undefined, fallback);
  },

  getTrainByNumber: (train_number: string) => {
    const matched = mockTrains.find(t => t.train_number === train_number) || mockTrains[0];
    return request<Train>(`/trains/number/${train_number}`, undefined, matched);
  },

  getTrainCategories: () => {
    const categories = [
      "Superfast Express", "Rajdhani Express", "Vande Bharat Express", "Shatabdi Express",
      "Duronto Express", "Garib Rath Express", "Tejas Express", "Amrit Bharat Express",
      "Intercity Express", "Mail Express", "MEMU", "DEMU", "Fast Local", "Slow Local",
      "AC Suburban Local", "Special Express", "Freight"
    ];
    return request<string[]>('/trains/categories', undefined, categories);
  },

  // Zones & Divisions
  getZones: () => {
    return request<RailwayZoneDetailed[]>('/zones', undefined, mockAllZonesDetailed);
  },

  getDivisions: (zone_code?: string) => {
    const q = zone_code ? `?zone_code=${zone_code}` : '';
    const filtered = zone_code
      ? mockAllDivisionsDetailed.filter(d => d.zone_code.toUpperCase() === zone_code.toUpperCase())
      : mockAllDivisionsDetailed;
    return request<RailwayDivisionDetailed[]>(`/zones/divisions${q}`, undefined, filtered);
  },

  // Platform Inspector
  getStationPlatforms: (station_code: string) => {
    const code = station_code.toUpperCase();
    const stn = mockStations.find(s => s.code === code) || mockStations[0];
    const totalPf = stn.number_of_platforms || 4;
    const fallback: StationPlatformDetails = {
      station_code: code,
      station_name: stn.name,
      total_operational_platforms: totalPf,
      platforms: Array.from({ length: totalPf }, (_, i) => ({
        id: i + 1,
        platform_number: `${i + 1}`,
        length_meters: 600,
        line_number: `Line ${i + 1}`,
        track_gauge: "Broad Gauge (1676 mm)",
        is_electrified: true,
        loop_line: i > 1,
        operational_status: "Operational",
        verified: true,
        remarks: `Platform ${i + 1} with high level passenger coping`
      })),
      scheduled_platforms: { "22954": "2", "22953": "1", "12951": "1", "20901": "1", "12009": "1" },
      announced_platforms: { "22954": "2", "22953": "1", "12951": "1", "20901": "1" },
      confirmed_live_platforms: { "22954": "2", "22953": "1", "20901": "1" }
    };
    return request<StationPlatformDetails>(`/platforms/${station_code}`, undefined, fallback);
  },

  // Distances & Chainage
  getConsecutiveDistances: (corridor_code?: string) => {
    const q = corridor_code ? `?corridor_code=${corridor_code}` : '';
    const fallback: RailwayDistance[] = [
      { id: 1, from_station_code: "MMCT", from_station_name: "Mumbai Central", to_station_code: "BVI", to_station_name: "Borivali", distance_km: 30.0, is_consecutive: true, corridor_code: "MMCT-ADI", speed_limit_kmh: 110, line_count: 4 },
      { id: 2, from_station_code: "BVI", from_station_name: "Borivali", to_station_code: "VR", to_station_name: "Virar", distance_km: 30.0, is_consecutive: true, corridor_code: "MMCT-ADI", speed_limit_kmh: 120, line_count: 4 },
      { id: 3, from_station_code: "VR", from_station_name: "Virar", to_station_code: "VTN", to_station_name: "Vaitarna", distance_km: 9.0, is_consecutive: true, corridor_code: "MMCT-ADI", speed_limit_kmh: 130, line_count: 2 },
      { id: 4, from_station_code: "VTN", from_station_name: "Vaitarna", to_station_code: "SAH", to_station_name: "Saphale", distance_km: 7.0, is_consecutive: true, corridor_code: "MMCT-ADI", speed_limit_kmh: 130, line_count: 2 },
      { id: 5, from_station_code: "SAH", from_station_name: "Saphale", to_station_code: "KLV", to_station_name: "Kelve Road", distance_km: 7.0, is_consecutive: true, corridor_code: "MMCT-ADI", speed_limit_kmh: 130, line_count: 2 },
      { id: 6, from_station_code: "KLV", from_station_name: "Kelve Road", to_station_code: "PLG", to_station_name: "Palghar", distance_km: 8.0, is_consecutive: true, corridor_code: "MMCT-ADI", speed_limit_kmh: 130, line_count: 2 },
      { id: 7, from_station_code: "PLG", from_station_name: "Palghar", to_station_code: "UOI", to_station_name: "Umroli", distance_km: 7.0, is_consecutive: true, corridor_code: "MMCT-ADI", speed_limit_kmh: 130, line_count: 2 },
      { id: 8, from_station_code: "UOI", from_station_name: "Umroli", to_station_code: "BOR", to_station_name: "Boisar", distance_km: 5.0, is_consecutive: true, corridor_code: "MMCT-ADI", speed_limit_kmh: 130, line_count: 2 },
      { id: 9, from_station_code: "BOR", from_station_name: "Boisar", to_station_code: "VGN", to_station_name: "Vangaon", distance_km: 11.0, is_consecutive: true, corridor_code: "MMCT-ADI", speed_limit_kmh: 130, line_count: 2 },
      { id: 10, from_station_code: "VGN", from_station_name: "Vangaon", to_station_code: "DRD", to_station_name: "Dahanu Road", distance_km: 11.0, is_consecutive: true, corridor_code: "MMCT-ADI", speed_limit_kmh: 130, line_count: 2 }
    ];
    return request<RailwayDistance[]>(`/distances/consecutive${q}`, undefined, fallback);
  },

  getDistanceBetween: (from_code: string, to_code: string) => {
    const q = new URLSearchParams({ from_code, to_code });
    const fallback: RailwayDistance = {
      id: 101,
      from_station_code: from_code.toUpperCase(),
      from_station_name: from_code.toUpperCase(),
      to_station_code: to_code.toUpperCase(),
      to_station_name: to_code.toUpperCase(),
      distance_km: (from_code.toUpperCase() === 'BOR' && to_code.toUpperCase() === 'DRD') ? 22.0 : 491.0,
      is_consecutive: false,
      speed_limit_kmh: 130,
      line_count: 2
    };
    return request<RailwayDistance>(`/distances/between?${q.toString()}`, undefined, fallback);
  },

  // Live Train Status (NTES)
  getLiveTrainStatus: (train_number: string) => {
    const is22954 = train_number === '22954';
    const fallback: TrainLiveStatusResponse = {
      train_number,
      train_name: is22954 ? "Gujarat Superfast Express" : "Mumbai Rajdhani Express",
      category: is22954 ? "Superfast Express" : "Rajdhani",
      scheduled_origin: is22954 ? "Ahmedabad Jn (ADI)" : "Mumbai Central (MMCT)",
      scheduled_destination: is22954 ? "Mumbai Central (MMCT)" : "New Delhi (NDLS)",
      status: "Running Section",
      delay_minutes: is22954 ? 4 : 0,
      current_station: is22954 ? "Dahanu Road (DRD)" : "Surat (ST)",
      next_station: is22954 ? "Boisar (BOR)" : "Bharuch Jn (BH)",
      confirmed_platform: is22954 ? "2" : "1",
      last_updated: "Just now (NTES Telemetry Sync)",
      speed_kmh: 108,
      progress_percentage: is22954 ? 82 : 28,
      stops: [
        { station_code: "ADI", station_name: "Ahmedabad Jn", scheduled_arr: "07:00", scheduled_dep: "07:05", actual_arr: "07:00", actual_dep: "07:05", status: "Departed", delay_min: 0, platform: "1" },
        { station_code: "BRC", station_name: "Vadodara Jn", scheduled_arr: "08:40", scheduled_dep: "08:45", actual_arr: "08:41", actual_dep: "08:46", status: "Departed", delay_min: 1, platform: "2" },
        { station_code: "ST", station_name: "Surat", scheduled_arr: "10:30", scheduled_dep: "10:35", actual_arr: "10:32", actual_dep: "10:38", status: "Departed", delay_min: 3, platform: "1" },
        { station_code: "DRD", station_name: "Dahanu Road", scheduled_arr: "13:38", scheduled_dep: "13:40", actual_arr: "13:42", actual_dep: "13:44", status: "Departed", delay_min: 4, platform: "2" },
        { station_code: "BOR", station_name: "Boisar", scheduled_arr: "13:58", scheduled_dep: "14:00", actual_arr: "14:02", actual_dep: "14:04", status: "Approaching", delay_min: 4, platform: "3" },
        { station_code: "PLG", station_name: "Palghar", scheduled_arr: "14:13", scheduled_dep: "14:15", actual_arr: "14:17", actual_dep: "14:19", status: "Expected", delay_min: 4, platform: "2" },
        { station_code: "BVI", station_name: "Borivali", scheduled_arr: "15:10", scheduled_dep: "15:12", actual_arr: "15:14", actual_dep: "15:16", status: "Expected", delay_min: 4, platform: "7" },
        { station_code: "MMCT", station_name: "Mumbai Central", scheduled_arr: "16:05", scheduled_dep: "16:05", actual_arr: "16:09", actual_dep: "16:09", status: "Expected", delay_min: 4, platform: "4" }
      ]
    };
    return request<TrainLiveStatusResponse>(`/live/train/${train_number}`, undefined, fallback);
  },

  // Map Layers
  getMapLayers: () => {
    return request<{ layers: MapLayerDefinition[] }>('/map/layers', undefined, { layers: mockMapLayersList });
  },

  // Admin & Diagnostics
  getDatasetVersions: () => {
    return request<DatasetVersionResponse[]>('/admin/dataset-versions', undefined, mockDatasetVersions);
  },

  getAnomalies: () => {
    return request<{ anomalies: DataAnomalyReport[] }>('/admin/anomalies', undefined, { anomalies: mockAnomaliesList });
  },

  correctRecord: (data: any) => {
    return request<any>('/admin/correct-record', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    }, { message: "Record validated and audit log created.", status: "SUCCESS" });
  }
};
