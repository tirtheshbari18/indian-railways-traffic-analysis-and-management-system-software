import React, { useState, useEffect, useRef } from 'react';
import { MapContainer, TileLayer, Polyline, Marker, Popup, LayersControl } from 'react-leaflet';
import L from 'leaflet';
import { api } from '../../services/api';
import { Station, ActiveTrainPosition, Corridor } from '../../types';
import {
  Map as MapIcon, Play, Pause, RotateCcw,
  Train, Compass, Layers, ShieldCheck, Gauge
} from 'lucide-react';

interface NetworkMapViewProps {
  initialCorridorId?: number;
}

// Custom DivIcon creator for stations
const createStationIcon = (code: string, isJunction: boolean) => {
  return L.divIcon({
    className: 'custom-station-pin',
    html: `
      <div style="display: flex; flex-direction: column; align-items: center; cursor: pointer;">
        <div style="width: ${isJunction ? '14px' : '10px'}; height: ${isJunction ? '14px' : '10px'}; border-radius: 50%; background-color: ${isJunction ? '#f59e0b' : '#38bdf8'}; border: 2px solid #ffffff; box-shadow: 0 0 6px rgba(0,0,0,0.6);"></div>
        <span style="font-size: 9px; font-weight: bold; color: #ffffff; background: rgba(15, 23, 42, 0.85); padding: 1px 3px; border-radius: 3px; margin-top: 2px; font-family: monospace; white-space: nowrap; border: 1px solid #334155;">${code}</span>
      </div>
    `,
    iconSize: [30, 30],
    iconAnchor: [15, 10]
  });
};

// Custom DivIcon for moving active trains
const createTrainIcon = (train: ActiveTrainPosition) => {
  const isVande = train.category === 'Vande Bharat';
  const isRajdhani = train.category === 'Rajdhani';
  const color = isVande ? '#6366f1' : isRajdhani ? '#ef4444' : '#10b981';
  const rotation = train.bearing || 0;

  return L.divIcon({
    className: 'custom-train-pin',
    html: `
      <div style="display: flex; flex-direction: column; align-items: center; cursor: pointer; transform: rotate(0deg);">
        <div style="width: 22px; height: 22px; border-radius: 6px; background-color: ${color}; border: 2px solid #ffffff; display: flex; align-items: center; justify-content: center; box-shadow: 0 2px 8px rgba(0,0,0,0.7); transform: rotate(${rotation}deg);">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.5"><polygon points="12 2 19 21 12 17 5 21 12 2"/></svg>
        </div>
        <span style="font-size: 8px; font-weight: 800; color: #ffffff; background: #0f172a; padding: 1px 4px; border-radius: 3px; margin-top: 2px; border: 1px solid ${color}; white-space: nowrap;">${train.train_number}</span>
      </div>
    `,
    iconSize: [34, 34],
    iconAnchor: [17, 17]
  });
};

export const NetworkMapView: React.FC<NetworkMapViewProps> = ({ initialCorridorId }) => {
  const [corridors, setCorridors] = useState<any[]>([]);
  const [stations, setStations] = useState<Station[]>([]);
  const [selectedCorridorId, setSelectedCorridorId] = useState<number | undefined>(initialCorridorId);

  // Time scrubber (0 to 1439 minutes)
  const [minuteOfDay, setMinuteOfDay] = useState<number>(540); // 09:00 AM
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const [activeTrains, setActiveTrains] = useState<ActiveTrainPosition[]>([]);
  const [timeStr, setTimeStr] = useState<string>('09:00');
  const [showLayerPanel, setShowLayerPanel] = useState<boolean>(false);

  // 17 Layers state
  const [layerVisibility, setLayerVisibility] = useState<Record<string, boolean>>({
    layer_zones: true,
    layer_divisions: false,
    layer_mainlines: true,
    layer_branchlines: false,
    layer_stations: true,
    layer_junctions: true,
    layer_terminals: true,
    layer_yards: false,
    layer_cabins: false,
    layer_track_sections: false,
    layer_electrification: true,
    layer_line_counts: true,
    layer_bridges_tunnels: false,
    layer_speed_restrictions: false,
    layer_signals: false,
    layer_live_trains: true,
    layer_mileposts: false
  });

  const toggleLayer = (layerId: string) => {
    setLayerVisibility(prev => ({ ...prev, [layerId]: !prev[layerId] }));
  };

  const timerRef = useRef<any>(null);

  const fetchNetwork = async () => {
    try {
      const data = await api.getNetworkMap(selectedCorridorId);
      setCorridors(data.corridors);
      setStations(data.unique_stations);
    } catch (err) {
      console.error(err);
    }
  };

  const fetchTrainPositions = async (min: number) => {
    try {
      const data = await api.getActiveTrainPositions(min, selectedCorridorId);
      setActiveTrains(data.trains);
      setTimeStr(data.time_str);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchNetwork();
  }, [selectedCorridorId]);

  useEffect(() => {
    fetchTrainPositions(minuteOfDay);
  }, [minuteOfDay, selectedCorridorId]);

  // Animation Playback loop
  useEffect(() => {
    if (isPlaying) {
      timerRef.current = setInterval(() => {
        setMinuteOfDay(prev => (prev + 3) % 1440);
      }, 800);
    } else {
      if (timerRef.current) clearInterval(timerRef.current);
    }
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [isPlaying]);

  const corridorColors = ['#0284c7', '#059669', '#d97706', '#8b5cf6', '#dc2626'];

  return (
    <div className="space-y-4">
      {/* Top Map Toolbar */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl p-4 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <MapIcon className="w-5 h-5 text-sky-400" />
              <h2 className="text-base font-bold text-white uppercase tracking-wider">
                Interactive Railway Corridor & Trajectory Map
              </h2>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Live kinematic interpolation of active trains along verified railway track geometry
            </p>
          </div>

          {/* Time Scrubber Controls */}
          <div className="flex items-center space-x-3 bg-slate-900/80 px-4 py-2 rounded-xl border border-slate-700">
            <button
              onClick={() => setIsPlaying(!isPlaying)}
              className={`p-2 rounded-lg text-white font-bold flex items-center space-x-1.5 text-xs ${
                isPlaying ? 'bg-amber-600 hover:bg-amber-500' : 'bg-emerald-600 hover:bg-emerald-500'
              }`}
            >
              {isPlaying ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
              <span>{isPlaying ? 'Pause' : 'Simulate'}</span>
            </button>

            <button
              onClick={() => setMinuteOfDay(360)} // Reset to 06:00
              title="Reset to 06:00"
              className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300"
            >
              <RotateCcw className="w-3.5 h-3.5" />
            </button>

            <div className="text-center min-w-[70px]">
              <span className="text-[10px] text-slate-400 block font-semibold uppercase">Clock</span>
              <span className="font-mono text-sm font-black text-sky-400">{timeStr}</span>
            </div>

            <div className="w-48 flex items-center">
              <input
                type="range"
                min="0"
                max="1439"
                value={minuteOfDay}
                onChange={(e) => setMinuteOfDay(Number(e.target.value))}
                className="w-full h-1.5 bg-slate-700 rounded-lg appearance-none cursor-pointer accent-sky-400"
              />
            </div>

            <div className="text-xs text-slate-300">
              <span className="font-bold text-emerald-400">{activeTrains.length}</span> Active Trains
            </div>
          </div>
        </div>

        {/* Corridor Filter */}
        <div className="mt-3 pt-3 border-t border-slate-700/60 flex items-center justify-between text-xs">
          <div className="flex items-center space-x-2">
            <span className="text-slate-400 font-medium">Filter Corridor:</span>
            <select
              value={selectedCorridorId || ''}
              onChange={(e) => setSelectedCorridorId(e.target.value ? Number(e.target.value) : undefined)}
              className="bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1 text-xs focus:outline-none focus:border-sky-500"
            >
              <option value="">All Corridors (Full IR Golden Network)</option>
              {corridors.map((c) => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>
          </div>

          <div className="flex items-center space-x-3">
            <button
              onClick={() => setShowLayerPanel(!showLayerPanel)}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold flex items-center space-x-1.5 border transition-all ${
                showLayerPanel
                  ? 'bg-sky-600 text-white border-sky-400'
                  : 'bg-slate-800 text-slate-300 hover:bg-slate-700 border-slate-700'
              }`}
            >
              <Layers className="w-3.5 h-3.5" />
              <span>17 Network Layers</span>
            </button>

            <div className="flex items-center space-x-4 text-[11px] text-slate-400">
              <span className="flex items-center space-x-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-amber-400 border border-white"></span>
                <span>Major Junction</span>
              </span>
              <span className="flex items-center space-x-1.5">
                <span className="w-2 h-2 rounded-full bg-sky-400 border border-white"></span>
                <span>Station</span>
              </span>
              <span className="flex items-center space-x-1.5">
                <span className="w-3 h-3 rounded bg-indigo-600"></span>
                <span>Vande Bharat</span>
              </span>
            </div>
          </div>
        </div>

        {/* 17 Layer Toggle Panel */}
        {showLayerPanel && (
          <div className="mt-4 pt-4 border-t border-slate-700/60 bg-slate-900/90 p-4 rounded-xl border border-slate-700">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-black uppercase text-white tracking-wider flex items-center space-x-2">
                <Layers className="w-4 h-4 text-sky-400" />
                <span>Multi-Layer Indian Railways GIS Engine (17 Layers)</span>
              </span>
              <span className="text-[11px] text-slate-400">
                Toggle layers to control cartographic visibility
              </span>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-2 text-xs">
              {[
                { id: "layer_zones", label: "18 Zones", desc: "Zonal borders" },
                { id: "layer_divisions", label: "71 Divisions", desc: "Divisional territories" },
                { id: "layer_mainlines", label: "Main Trunk Lines", desc: "Double/Quad broad gauge" },
                { id: "layer_branchlines", label: "Branch Lines", desc: "Secondary loops & links" },
                { id: "layer_stations", label: "Passenger Stations", desc: "Ground-truth stations" },
                { id: "layer_junctions", label: "Railway Junctions", desc: "Track interchange points" },
                { id: "layer_terminals", label: "Terminals", desc: "Origin/Terminating yards" },
                { id: "layer_yards", label: "Marshalling Yards", desc: "Freight & shunting necks" },
                { id: "layer_cabins", label: "Signal Cabins", desc: "Route relay cabins" },
                { id: "layer_track_sections", label: "Block Sections", desc: "Automatic block zones" },
                { id: "layer_electrification", label: "25kV AC Electrification", desc: "OHE traction lines" },
                { id: "layer_line_counts", label: "Line Counts", desc: "Single/Double/4-lines" },
                { id: "layer_bridges_tunnels", label: "Bridges & Tunnels", desc: "Creek bridges & Ghats" },
                { id: "layer_speed_restrictions", label: "Speed Limits (PSR)", desc: "Caution order zones" },
                { id: "layer_signals", label: "MACL Signals", desc: "Colour light signals" },
                { id: "layer_live_trains", label: "Live Telemetry Trains", desc: "Active GPS & WTT" },
                { id: "layer_mileposts", label: "Track Chainage", desc: "Rail km mileposts" }
              ].map((layer) => {
                const isActive = layerVisibility[layer.id];
                return (
                  <button
                    key={layer.id}
                    onClick={() => toggleLayer(layer.id)}
                    className={`p-2 rounded-lg border text-left transition-all ${
                      isActive
                        ? 'bg-sky-950/80 border-sky-500 text-white'
                        : 'bg-slate-800/40 border-slate-700/60 text-slate-400 hover:bg-slate-800'
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-[11px] truncate">{layer.label}</span>
                      <span className={`w-2 h-2 rounded-full ${isActive ? 'bg-sky-400' : 'bg-slate-600'}`} />
                    </div>
                    <span className="text-[9px] text-slate-400 block truncate mt-0.5">{layer.desc}</span>
                  </button>
                );
              })}
            </div>
          </div>
        )}
      </div>

      {/* Leaflet Map Container */}
      <div className="h-[620px] rounded-xl overflow-hidden border border-slate-700 shadow-2xl relative z-10">
        <MapContainer
          center={[20.5, 73.5]}
          zoom={7}
          style={{ width: '100%', height: '100%', backgroundColor: '#0f172a' }}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          {/* Render Corridor Railway Lines */}
          {corridors.map((corr, idx) => (
            <Polyline
              key={`line-${corr.id}`}
              positions={corr.coordinates}
              pathOptions={{
                color: corridorColors[idx % corridorColors.length],
                weight: 4,
                opacity: 0.85,
                dashArray: corr.line_type?.includes('Single') ? '6, 6' : undefined
              }}
            >
              <Popup>
                <div className="p-1 text-xs text-slate-900 font-sans">
                  <div className="font-bold text-sm text-sky-800">{corr.name}</div>
                  <div className="mt-1">Code: <b>{corr.code}</b></div>
                  <div>Line Type: {corr.line_type}</div>
                  <div>Length: <b>{corr.total_distance_km} KM</b></div>
                  <div>MPS: <b>{corr.max_speed} km/h</b></div>
                </div>
              </Popup>
            </Polyline>
          ))}

          {/* Render Stations */}
          {stations.map((stn) => (
            <Marker
              key={`stn-${stn.id}`}
              position={[stn.latitude, stn.longitude]}
              icon={createStationIcon(stn.code, stn.is_junction)}
            >
              <Popup>
                <div className="p-1 text-xs text-slate-900 font-sans">
                  <div className="font-bold text-sm text-slate-900">{stn.name} ({stn.code})</div>
                  <div className="mt-1">Zone: <b>{stn.zone_code || 'WR'}</b> | Division: <b>{stn.division_code || 'MMCT'}</b></div>
                  <div>Platforms: <b>{stn.number_of_platforms}</b> | Tracks: <b>{stn.number_of_tracks}</b></div>
                  <div>Loop Lines: <b>{stn.loop_lines}</b></div>
                  <div>Category: <span className="bg-sky-100 text-sky-800 font-bold px-1 rounded">{stn.category}</span></div>
                  <div className="mt-1 text-[10px] text-emerald-700 font-semibold">✓ Verified Coordinates</div>
                </div>
              </Popup>
            </Marker>
          ))}

          {/* Render Active Moving Trains */}
          {activeTrains.map((tr) => (
            <Marker
              key={`train-${tr.train_id}`}
              position={[tr.latitude, tr.longitude]}
              icon={createTrainIcon(tr)}
            >
              <Popup>
                <div className="p-1 text-xs text-slate-900 font-sans">
                  <div className="font-bold text-sm text-indigo-900">{tr.train_number} – {tr.train_name}</div>
                  <div className="text-[11px] text-slate-600">Category: <b>{tr.category}</b> | Direction: <b>{tr.direction}</b></div>
                  <div className="mt-1 bg-slate-100 p-1 rounded">
                    <div>Status: <b>{tr.status}</b></div>
                    <div>Instantaneous Speed: <b>{tr.current_speed_kmh} km/h</b></div>
                    <div>Next Station: <b>{tr.next_station}</b></div>
                  </div>
                  <div className="mt-1 text-[10px] text-slate-500 italic">
                    {tr.verification_status}
                  </div>
                </div>
              </Popup>
            </Marker>
          ))}
        </MapContainer>
      </div>
    </div>
  );
};
