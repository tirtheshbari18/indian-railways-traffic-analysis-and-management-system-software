import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { CrossingEvent, Corridor } from '../../types';
import {
  GitMerge, Play, Download, Search, CheckCircle2,
  AlertTriangle, Activity, ArrowDownRight, ArrowUpRight,
  ShieldCheck, RefreshCw
} from 'lucide-react';

interface CrossingAnalysisViewProps {
  initialCorridorId?: number;
}

export const CrossingAnalysisView: React.FC<CrossingAnalysisViewProps> = ({ initialCorridorId }) => {
  const [events, setEvents] = useState<CrossingEvent[]>([]);
  const [corridors, setCorridors] = useState<Corridor[]>([]);
  const [selectedCorridorId, setSelectedCorridorId] = useState<number | undefined>(initialCorridorId);
  const [selectedStatus, setSelectedStatus] = useState<string>('');
  const [searchTrain, setSearchTrain] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [runningEngine, setRunningEngine] = useState(false);

  const fetchCorridors = async () => {
    try {
      const data = await api.getCorridors();
      setCorridors(data);
      if (!selectedCorridorId && data.length > 0) {
        setSelectedCorridorId(data[0].id);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchCrossingEvents = async () => {
    setLoading(true);
    try {
      const data = await api.getCrossingEvents({
        corridor_id: selectedCorridorId,
        verification_status: selectedStatus || undefined,
        train_number: searchTrain || undefined
      });
      setEvents(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCorridors();
  }, []);

  useEffect(() => {
    fetchCrossingEvents();
  }, [selectedCorridorId, selectedStatus, searchTrain]);

  const handleRunEngine = async () => {
    if (!selectedCorridorId) return;
    setRunningEngine(true);
    try {
      const res = await api.runCrossingEngine(selectedCorridorId);
      alert(`${res.message} Detected ${res.events_detected_count} crossing events.`);
      fetchCrossingEvents();
    } catch (err: any) {
      alert(`Crossing engine failed: ${err.message}`);
    } finally {
      setRunningEngine(false);
    }
  };

  const downloadCsv = () => {
    if (!selectedCorridorId) return;
    window.open(`/api/v1/reports/crossings/csv?corridor_id=${selectedCorridorId}`, '_blank');
  };

  const downloadPdf = () => {
    if (!selectedCorridorId) return;
    window.open(`/api/v1/reports/crossings/pdf?corridor_id=${selectedCorridorId}`, '_blank');
  };

  return (
    <div className="space-y-6">
      {/* Title & Control Bar */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl p-4 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <GitMerge className="w-5 h-5 text-cyan-400" />
              <h2 className="text-base font-bold text-white uppercase tracking-wider">
                Railway Train Crossing Analysis Engine
              </h2>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Opposite-direction (UP vs DOWN) corridor traversal analysis, simultaneous station dwells & section trajectory intersections
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button
              onClick={handleRunEngine}
              disabled={runningEngine || !selectedCorridorId}
              className="flex items-center space-x-1.5 px-3.5 py-2 bg-cyan-600 hover:bg-cyan-500 disabled:bg-slate-700 text-white rounded-lg text-xs font-semibold shadow-sm transition-colors"
            >
              <Play className={`w-3.5 h-3.5 ${runningEngine ? 'animate-spin' : ''}`} />
              <span>{runningEngine ? 'Analyzing...' : 'Run Crossing Engine'}</span>
            </button>

            <button
              onClick={downloadCsv}
              disabled={!selectedCorridorId}
              className="flex items-center space-x-1.5 px-3 py-2 bg-slate-700 hover:bg-slate-600 text-slate-200 rounded-lg text-xs font-medium"
            >
              <Download className="w-3.5 h-3.5 text-sky-400" />
              <span>Export CSV</span>
            </button>

            <button
              onClick={downloadPdf}
              disabled={!selectedCorridorId}
              className="flex items-center space-x-1.5 px-3 py-2 bg-slate-700 hover:bg-slate-600 text-slate-200 rounded-lg text-xs font-medium"
            >
              <Download className="w-3.5 h-3.5 text-rose-400" />
              <span>Official PDF</span>
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="mt-4 pt-4 border-t border-slate-700/70 flex flex-wrap items-center gap-4 text-xs">
          <div className="flex items-center space-x-2">
            <label className="text-slate-400 font-medium">Corridor:</label>
            <select
              value={selectedCorridorId || ''}
              onChange={(e) => setSelectedCorridorId(Number(e.target.value))}
              className="bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-cyan-500"
            >
              {corridors.map((c) => (
                <option key={c.id} value={c.id}>{c.name} ({c.code})</option>
              ))}
            </select>
          </div>

          <div className="flex items-center space-x-2">
            <label className="text-slate-400 font-medium">Verification Status:</label>
            <select
              value={selectedStatus}
              onChange={(e) => setSelectedStatus(e.target.value)}
              className="bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-cyan-500"
            >
              <option value="">All Statuses</option>
              <option value="Verified">Verified Actual (COA Log)</option>
              <option value="Predicted">Predicted (Timetable Match)</option>
              <option value="Simulated">Simulated (Section Trajectory)</option>
            </select>
          </div>

          <div className="flex items-center space-x-2 flex-1 max-w-xs">
            <Search className="w-4 h-4 text-slate-400" />
            <input
              type="text"
              placeholder="Search train no..."
              value={searchTrain}
              onChange={(e) => setSearchTrain(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-cyan-500"
            />
          </div>
        </div>
      </div>

      {/* Events Table */}
      <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <span className="font-bold text-white text-sm">Detected Crossing Events</span>
            <span className="text-xs px-2 py-0.5 rounded bg-cyan-950 text-cyan-300 border border-cyan-800">
              {events.length} Events
            </span>
          </div>
          <span className="text-xs text-slate-400">
            Mathematical Precision: Segment-level Kinematics
          </span>
        </div>

        <div className="overflow-x-auto border border-slate-700/80 rounded-lg">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-900/90 text-slate-400 uppercase text-[10px] font-semibold border-b border-slate-700">
              <tr>
                <th className="py-3 px-3">Sched Time</th>
                <th className="py-3 px-3">Crossing Location / Section</th>
                <th className="py-3 px-3">Train 1 (DOWN Direction)</th>
                <th className="py-3 px-3">Train 2 (UP Direction)</th>
                <th className="py-3 px-3">Verification & Confidence</th>
                <th className="py-3 px-3">Data Source Reference</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-700/60 text-slate-300">
              {events.length === 0 ? (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-slate-500">
                    No crossing events matching the filters. Click "Run Crossing Engine" to compute.
                  </td>
                </tr>
              ) : (
                events.map((ev) => {
                  const isVerified = ev.verification_status === 'Verified';
                  const isSimulated = ev.verification_status === 'Simulated';
                  return (
                    <tr key={ev.id} className="hover:bg-slate-700/30 transition-colors">
                      <td className="py-3 px-3 font-mono font-bold text-cyan-400">
                        {ev.scheduled_crossing_time}
                      </td>

                      <td className="py-3 px-3">
                        <span className="font-semibold text-white block">{ev.location_name}</span>
                        {ev.notes && <span className="text-[11px] text-slate-400">{ev.notes}</span>}
                      </td>

                      {/* Train 1 */}
                      <td className="py-3 px-3">
                        <div className="flex items-center space-x-1.5">
                          <ArrowDownRight className="w-3.5 h-3.5 text-sky-400" />
                          <span className="font-mono font-bold text-sky-300">{ev.train1_number}</span>
                          <span className="text-[11px] text-slate-300 truncate max-w-[140px]">{ev.train1_name}</span>
                        </div>
                        <div className="text-[10px] text-slate-400 ml-5">
                          Arr: {ev.train1_scheduled_arr || '--:--'} | Dep: {ev.train1_scheduled_dep || '--:--'}
                        </div>
                      </td>

                      {/* Train 2 */}
                      <td className="py-3 px-3">
                        <div className="flex items-center space-x-1.5">
                          <ArrowUpRight className="w-3.5 h-3.5 text-indigo-400" />
                          <span className="font-mono font-bold text-indigo-300">{ev.train2_number}</span>
                          <span className="text-[11px] text-slate-300 truncate max-w-[140px]">{ev.train2_name}</span>
                        </div>
                        <div className="text-[10px] text-slate-400 ml-5">
                          Arr: {ev.train2_scheduled_arr || '--:--'} | Dep: {ev.train2_scheduled_dep || '--:--'}
                        </div>
                      </td>

                      {/* Status */}
                      <td className="py-3 px-3">
                        <div className="flex items-center space-x-1.5">
                          {isVerified ? (
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                          ) : isSimulated ? (
                            <Activity className="w-3.5 h-3.5 text-purple-400" />
                          ) : (
                            <AlertTriangle className="w-3.5 h-3.5 text-sky-400" />
                          )}
                          <span
                            className={`px-2 py-0.5 rounded text-[10px] font-semibold border ${
                              isVerified
                                ? 'bg-emerald-950 text-emerald-300 border-emerald-800'
                                : isSimulated
                                ? 'bg-purple-950 text-purple-300 border-purple-800'
                                : 'bg-sky-950 text-sky-300 border-sky-800'
                            }`}
                          >
                            {ev.verification_status} ({Math.round(ev.confidence_score * 100)}%)
                          </span>
                        </div>
                      </td>

                      {/* Source */}
                      <td className="py-3 px-3 text-[11px] text-slate-400">
                        {ev.source_name || 'Working Timetable Master 2026'}
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
