import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { IntermediateSectionAnalysis, Corridor, Station } from '../../types';
import {
  MapPin, ArrowRight, ChevronDown, ChevronRight,
  GitMerge, GitBranch, Warehouse, Train, CheckCircle2,
  Layers, Download
} from 'lucide-react';

export const IntermediateAnalysisView: React.FC = () => {
  const [corridors, setCorridors] = useState<Corridor[]>([]);
  const [selectedCorridorId, setSelectedCorridorId] = useState<number | undefined>(undefined);
  const [corridorStations, setCorridorStations] = useState<Station[]>([]);
  const [fromStationId, setFromStationId] = useState<number | undefined>(undefined);
  const [toStationId, setToStationId] = useState<number | undefined>(undefined);

  const [analysis, setAnalysis] = useState<IntermediateSectionAnalysis | null>(null);
  const [loading, setLoading] = useState(false);
  const [expandedStations, setExpandedStations] = useState<Record<number, boolean>>({});

  const fetchCorridors = async () => {
    try {
      const data = await api.getCorridors();
      setCorridors(data);
      if (data.length > 0) {
        setSelectedCorridorId(data[0].id);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const loadCorridorStations = async (corridorId: number) => {
    try {
      const c = await api.getCorridor(corridorId);
      const stns = c.corridor_stations?.map(cs => cs.station!).filter(Boolean) || [];
      setCorridorStations(stns);
      if (stns.length >= 2) {
        setFromStationId(stns[0].id);
        setToStationId(stns[Math.min(stns.length - 1, 6)].id);
      }
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchCorridors();
  }, []);

  useEffect(() => {
    if (selectedCorridorId) {
      loadCorridorStations(selectedCorridorId);
    }
  }, [selectedCorridorId]);

  const handleAnalyze = async () => {
    if (!selectedCorridorId || !fromStationId || !toStationId) return;
    if (fromStationId === toStationId) {
      alert('Please select two distinct stations along the corridor.');
      return;
    }

    setLoading(true);
    try {
      const res = await api.getIntermediateAnalysis(selectedCorridorId, fromStationId, toStationId);
      setAnalysis(res);
      // Auto-expand first 2
      const initExp: Record<number, boolean> = {};
      res.intermediate_stations.slice(0, 2).forEach(s => {
        initExp[s.station_id] = true;
      });
      setExpandedStations(initExp);
    } catch (err: any) {
      alert(`Analysis failed: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const toggleExpand = (stationId: number) => {
    setExpandedStations(prev => ({
      ...prev,
      [stationId]: !prev[stationId]
    }));
  };

  const expandAll = () => {
    if (!analysis) return;
    const allExp: Record<number, boolean> = {};
    analysis.intermediate_stations.forEach(s => {
      allExp[s.station_id] = true;
    });
    setExpandedStations(allExp);
  };

  const collapseAll = () => {
    setExpandedStations({});
  };

  return (
    <div className="space-y-6">
      {/* Selection Control Bar */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl p-4 shadow-sm">
        <div className="flex items-center space-x-2 mb-3">
          <MapPin className="w-5 h-5 text-emerald-400" />
          <h2 className="text-base font-bold text-white uppercase tracking-wider">
            Intermediate Railway Station & Sub-Section Traffic Analysis
          </h2>
        </div>
        <p className="text-xs text-slate-400 mb-4">
          Select origin and destination stations on any corridor to dynamically extract intermediate stations, inter-station distances, stopping vs passing traffic, crossings, and yard occupancy.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 text-xs">
          <div>
            <label className="text-slate-400 block mb-1 font-medium">Railway Corridor:</label>
            <select
              value={selectedCorridorId || ''}
              onChange={(e) => setSelectedCorridorId(Number(e.target.value))}
              className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-lg p-2 focus:outline-none focus:border-emerald-500"
            >
              {corridors.map((c) => (
                <option key={c.id} value={c.id}>{c.name} ({c.code})</option>
              ))}
            </select>
          </div>

          <div>
            <label className="text-slate-400 block mb-1 font-medium">Starting Station (From):</label>
            <select
              value={fromStationId || ''}
              onChange={(e) => setFromStationId(Number(e.target.value))}
              className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-lg p-2 focus:outline-none focus:border-emerald-500"
            >
              {corridorStations.map((s) => (
                <option key={s.id} value={s.id}>{s.name} ({s.code})</option>
              ))}
            </select>
          </div>

          <div>
            <label className="text-slate-400 block mb-1 font-medium">Ending Station (To):</label>
            <select
              value={toStationId || ''}
              onChange={(e) => setToStationId(Number(e.target.value))}
              className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-lg p-2 focus:outline-none focus:border-emerald-500"
            >
              {corridorStations.map((s) => (
                <option key={s.id} value={s.id}>{s.name} ({s.code})</option>
              ))}
            </select>
          </div>

          <div className="flex items-end">
            <button
              onClick={handleAnalyze}
              disabled={loading || !fromStationId || !toStationId}
              className="w-full py-2 bg-emerald-600 hover:bg-emerald-500 disabled:bg-slate-700 text-white font-bold rounded-lg transition-colors flex items-center justify-center space-x-2"
            >
              <Train className="w-4 h-4" />
              <span>{loading ? 'Extracting Section...' : 'Analyze Section'}</span>
            </button>
          </div>
        </div>
      </div>

      {/* Analysis Result */}
      {analysis && (
        <div className="space-y-6">
          {/* Section Summary Banner */}
          <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <div className="flex items-center space-x-2">
                  <span className="text-lg font-black text-white">
                    {analysis.from_station_name} ({analysis.from_station_code})
                  </span>
                  <ArrowRight className="w-5 h-5 text-emerald-400" />
                  <span className="text-lg font-black text-white">
                    {analysis.to_station_name} ({analysis.to_station_code})
                  </span>
                </div>
                <p className="text-xs text-slate-400 mt-1">
                  Corridor: {analysis.corridor_name} | Total Distance: <b>{analysis.total_distance_km} KM</b>
                </p>
              </div>

              <div className="flex items-center space-x-3 text-xs">
                <button
                  onClick={expandAll}
                  className="px-2.5 py-1 rounded bg-slate-700 hover:bg-slate-600 text-slate-200"
                >
                  Expand All
                </button>
                <button
                  onClick={collapseAll}
                  className="px-2.5 py-1 rounded bg-slate-700 hover:bg-slate-600 text-slate-200"
                >
                  Collapse All
                </button>
              </div>
            </div>

            {/* Quick Metrics */}
            <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-4 pt-4 border-t border-slate-700/70 text-xs">
              <div className="bg-slate-900/60 p-3 rounded-lg border border-slate-700/60">
                <span className="text-slate-400 block text-[10px]">Intermediate Stations:</span>
                <span className="text-lg font-bold text-white">{analysis.intermediate_stations_count} Stations</span>
              </div>
              <div className="bg-slate-900/60 p-3 rounded-lg border border-slate-700/60">
                <span className="text-slate-400 block text-[10px]">Through Trains:</span>
                <span className="text-lg font-bold text-sky-400">{analysis.total_trains_through_section} Active Trains</span>
              </div>
              <div className="bg-slate-900/60 p-3 rounded-lg border border-slate-700/60">
                <span className="text-slate-400 block text-[10px]">Crossings in Section:</span>
                <span className="text-lg font-bold text-cyan-400">{analysis.crossing_events_in_section.length} Crossings</span>
              </div>
              <div className="bg-slate-900/60 p-3 rounded-lg border border-slate-700/60">
                <span className="text-slate-400 block text-[10px]">Overtakes in Section:</span>
                <span className="text-lg font-bold text-purple-400">{analysis.overtaking_events_in_section.length} Overtakes</span>
              </div>
            </div>
          </div>

          {/* Intermediate Stations Sequential Cards */}
          <div className="space-y-3">
            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider px-1">
              Station Sequence Profile & Inter-Station Distances
            </h3>

            {analysis.intermediate_stations.map((st) => {
              const isExpanded = !!expandedStations[st.station_id];
              return (
                <div
                  key={st.station_id}
                  className="bg-slate-800/90 border border-slate-700/80 rounded-xl overflow-hidden transition-all shadow-sm"
                >
                  {/* Station Header Row */}
                  <div
                    onClick={() => toggleExpand(st.station_id)}
                    className="p-4 flex flex-wrap items-center justify-between gap-3 cursor-pointer hover:bg-slate-700/30 transition-colors"
                  >
                    <div className="flex items-center space-x-3">
                      <button className="text-slate-400 hover:text-white">
                        {isExpanded ? <ChevronDown className="w-4 h-4 text-emerald-400" /> : <ChevronRight className="w-4 h-4" />}
                      </button>

                      <div className="w-6 h-6 rounded-full bg-slate-900 flex items-center justify-center text-xs font-bold text-sky-400 border border-slate-700">
                        {st.sequence}
                      </div>

                      <div>
                        <div className="flex items-center space-x-2">
                          <span className="font-mono font-bold text-white text-sm bg-slate-900/70 px-2 py-0.5 rounded border border-slate-700">
                            {st.station_code}
                          </span>
                          <span className="font-bold text-white text-sm">{st.station_name}</span>
                        </div>
                        <span className="text-[11px] text-slate-400">
                          Platforms: <b>{st.platforms}</b> | Loop Lines: <b>{st.loop_lines}</b>
                        </span>
                      </div>
                    </div>

                    <div className="flex flex-wrap items-center gap-4 text-xs">
                      {/* Distances */}
                      <div className="text-right">
                        <span className="text-white font-bold block">{st.distance_from_origin} KM from start</span>
                        <span className="text-[10px] text-emerald-400">
                          {st.distance_from_previous > 0 ? `+${st.distance_from_previous} KM from prev` : 'Origin milestone'}
                        </span>
                      </div>

                      {/* Stops vs Through pills */}
                      <div className="flex items-center space-x-2">
                        <span className="px-2.5 py-1 rounded bg-amber-950/80 text-amber-300 border border-amber-800 font-semibold text-[11px]">
                          {st.trains_stopping_count} Stopping
                        </span>
                        <span className="px-2.5 py-1 rounded bg-slate-700/80 text-slate-300 font-semibold text-[11px]">
                          {st.trains_passing_count} Through
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Expanded Station Details */}
                  {isExpanded && (
                    <div className="p-4 bg-slate-900/70 border-t border-slate-700/70 space-y-4 text-xs">
                      {/* Stopping Trains */}
                      {st.stopping_trains.length > 0 && (
                        <div>
                          <h5 className="font-bold text-amber-300 text-[11px] uppercase tracking-wider mb-2">
                            Scheduled Stopping Trains at {st.station_code} ({st.stopping_trains.length})
                          </h5>
                          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
                            {st.stopping_trains.map((t, idx) => (
                              <div key={idx} className="bg-slate-800/80 p-2.5 rounded-lg border border-slate-700/60">
                                <div className="flex items-center justify-between">
                                  <span className="font-mono font-bold text-sky-400">{t.train_number}</span>
                                  <span className="text-[10px] text-amber-300 font-semibold">
                                    {t.halt_duration_minutes}m Halt (PF-{t.platform})
                                  </span>
                                </div>
                                <span className="font-medium text-white block truncate text-[11px] mt-0.5">{t.train_name}</span>
                                <span className="text-[10px] text-slate-400 font-mono mt-1 block">
                                  Arr: {t.arrival_time} | Dep: {t.departure_time}
                                </span>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Passing Trains */}
                      {st.passing_trains.length > 0 && (
                        <div>
                          <h5 className="font-bold text-slate-400 text-[11px] uppercase tracking-wider mb-2">
                            Non-stop Speed Passing Trains at {st.station_code} ({st.passing_trains.length})
                          </h5>
                          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
                            {st.passing_trains.map((t, idx) => (
                              <div key={idx} className="bg-slate-800/40 p-2.5 rounded-lg border border-slate-700/40">
                                <div className="flex items-center justify-between">
                                  <span className="font-mono font-bold text-slate-300">{t.train_number}</span>
                                  <span className="text-[10px] text-slate-400">Through Pass</span>
                                </div>
                                <span className="font-medium text-slate-200 block truncate text-[11px] mt-0.5">{t.train_name}</span>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};
