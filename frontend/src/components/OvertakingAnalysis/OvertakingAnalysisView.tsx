import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { OvertakingEvent, Corridor } from '../../types';
import {
  GitBranch, Play, Download, Search, CheckCircle2,
  AlertTriangle, Activity, ArrowRight, ShieldCheck,
  Clock, Calendar
} from 'lucide-react';

interface OvertakingAnalysisViewProps {
  initialCorridorId?: number;
}

export const OvertakingAnalysisView: React.FC<OvertakingAnalysisViewProps> = ({ initialCorridorId }) => {
  const [events, setEvents] = useState<OvertakingEvent[]>([]);
  const [corridors, setCorridors] = useState<Corridor[]>([]);
  const [selectedCorridorId, setSelectedCorridorId] = useState<number | undefined>(initialCorridorId);
  const [selectedWeekday, setSelectedWeekday] = useState<number | undefined>(undefined);
  const [selectedCategory, setSelectedCategory] = useState<string>('');
  const [searchTrain, setSearchTrain] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [runningEngine, setRunningEngine] = useState(false);

  const weekdays = [
    { label: 'All Days', value: undefined },
    { label: 'Monday', value: 0 },
    { label: 'Tuesday', value: 1 },
    { label: 'Wednesday', value: 2 },
    { label: 'Thursday', value: 3 },
    { label: 'Friday', value: 4 },
    { label: 'Saturday', value: 5 },
    { label: 'Sunday', value: 6 }
  ];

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

  const fetchOvertakingEvents = async () => {
    setLoading(true);
    try {
      const data = await api.getOvertakingEvents({
        corridor_id: selectedCorridorId,
        weekday: selectedWeekday,
        category: selectedCategory || undefined,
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
    fetchOvertakingEvents();
  }, [selectedCorridorId, selectedWeekday, selectedCategory, searchTrain]);

  const handleRunEngine = async () => {
    if (!selectedCorridorId) return;
    setRunningEngine(true);
    try {
      const res = await api.runOvertakingEngine(selectedCorridorId);
      alert(`${res.message} Detected ${res.events_detected_count} overtaking events.`);
      fetchOvertakingEvents();
    } catch (err: any) {
      alert(`Overtaking engine failed: ${err.message}`);
    } finally {
      setRunningEngine(false);
    }
  };

  const downloadCsv = () => {
    if (!selectedCorridorId) return;
    window.open(`/api/v1/reports/overtakings/csv?corridor_id=${selectedCorridorId}`, '_blank');
  };

  const downloadPdf = () => {
    if (!selectedCorridorId) return;
    window.open(`/api/v1/reports/overtakings/pdf?corridor_id=${selectedCorridorId}`, '_blank');
  };

  return (
    <div className="space-y-6">
      {/* Control Bar */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl p-4 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <GitBranch className="w-5 h-5 text-purple-400" />
              <h2 className="text-base font-bold text-white uppercase tracking-wider">
                Railway Train Overtaking & Precedence Module
              </h2>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              High-priority trains overtaking slower express & freight services on loop lines and multi-track sections
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button
              onClick={handleRunEngine}
              disabled={runningEngine || !selectedCorridorId}
              className="flex items-center space-x-1.5 px-3.5 py-2 bg-purple-600 hover:bg-purple-500 disabled:bg-slate-700 text-white rounded-lg text-xs font-semibold shadow-sm transition-colors"
            >
              <Play className={`w-3.5 h-3.5 ${runningEngine ? 'animate-spin' : ''}`} />
              <span>{runningEngine ? 'Analyzing...' : 'Run Overtaking Engine'}</span>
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
              className="bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-purple-500"
            >
              {corridors.map((c) => (
                <option key={c.id} value={c.id}>{c.name} ({c.code})</option>
              ))}
            </select>
          </div>

          <div className="flex items-center space-x-2">
            <label className="text-slate-400 font-medium">Weekday:</label>
            <select
              value={selectedWeekday === undefined ? '' : selectedWeekday}
              onChange={(e) => setSelectedWeekday(e.target.value === '' ? undefined : Number(e.target.value))}
              className="bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-purple-500"
            >
              {weekdays.map((w, idx) => (
                <option key={idx} value={w.value === undefined ? '' : w.value}>{w.label}</option>
              ))}
            </select>
          </div>

          <div className="flex items-center space-x-2">
            <label className="text-slate-400 font-medium">Overtaking Category:</label>
            <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-purple-500"
            >
              <option value="">All Categories</option>
              <option value="Vande Bharat">Vande Bharat</option>
              <option value="Rajdhani">Rajdhani</option>
              <option value="Shatabdi">Shatabdi</option>
              <option value="Superfast">Superfast</option>
            </select>
          </div>

          <div className="flex items-center space-x-2 flex-1 max-w-xs">
            <Search className="w-4 h-4 text-slate-400" />
            <input
              type="text"
              placeholder="Search train no..."
              value={searchTrain}
              onChange={(e) => setSearchTrain(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-purple-500"
            />
          </div>
        </div>
      </div>

      {/* Events Table */}
      <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <span className="font-bold text-white text-sm">Detected Overtaking Events</span>
            <span className="text-xs px-2 py-0.5 rounded bg-purple-950 text-purple-300 border border-purple-800">
              {events.length} Events
            </span>
          </div>
          <span className="text-xs text-slate-400">
            Loop Line Detention & Precedence Sequencing
          </span>
        </div>

        <div className="overflow-x-auto border border-slate-700/80 rounded-lg">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-900/90 text-slate-400 uppercase text-[10px] font-semibold border-b border-slate-700">
              <tr>
                <th className="py-3 px-3">Time</th>
                <th className="py-3 px-3">Overtake Location</th>
                <th className="py-3 px-3">Overtaking Train (Faster)</th>
                <th className="py-3 px-3">Overtaken Train (Slower)</th>
                <th className="py-3 px-3">Loop Detention / Delta</th>
                <th className="py-3 px-3">Status</th>
                <th className="py-3 px-3">Source & Verification</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-700/60 text-slate-300">
              {events.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-8 text-center text-slate-500">
                    No overtaking events found for the active filter. Click "Run Overtaking Engine" to recalculate.
                  </td>
                </tr>
              ) : (
                events.map((ev) => {
                  const isVerified = ev.verification_status === 'Verified';
                  return (
                    <tr key={ev.id} className="hover:bg-slate-700/30 transition-colors">
                      <td className="py-3 px-3 font-mono font-bold text-purple-400">
                        {ev.scheduled_overtake_time}
                      </td>

                      <td className="py-3 px-3">
                        <span className="font-semibold text-white block">{ev.location_name}</span>
                        {ev.notes && <span className="text-[11px] text-slate-400">{ev.notes}</span>}
                      </td>

                      {/* Overtaking Train */}
                      <td className="py-3 px-3">
                        <div className="flex items-center space-x-1.5">
                          <span className="font-mono font-bold text-sky-400 bg-sky-950/80 px-1.5 py-0.5 rounded border border-sky-800">
                            {ev.overtaking_train_number}
                          </span>
                          <span className="font-medium text-white truncate max-w-[140px]">{ev.overtaking_train_name}</span>
                        </div>
                        <span className="text-[10px] text-slate-400 ml-1">
                          Category: <b className="text-sky-300">{ev.overtaking_category}</b>
                        </span>
                      </td>

                      {/* Overtaken Train */}
                      <td className="py-3 px-3">
                        <div className="flex items-center space-x-1.5">
                          <span className="font-mono font-bold text-amber-400 bg-amber-950/80 px-1.5 py-0.5 rounded border border-amber-800">
                            {ev.overtaken_train_number}
                          </span>
                          <span className="font-medium text-slate-300 truncate max-w-[140px]">{ev.overtaken_train_name}</span>
                        </div>
                        <span className="text-[10px] text-slate-400 ml-1">
                          Category: <b className="text-amber-300">{ev.overtaken_category}</b>
                        </span>
                      </td>

                      {/* Detention */}
                      <td className="py-3 px-3">
                        {ev.overtaken_halt_minutes > 0 ? (
                          <div className="flex items-center space-x-1 text-amber-400 font-medium">
                            <Clock className="w-3.5 h-3.5" />
                            <span>{ev.overtaken_halt_minutes} min halt</span>
                          </div>
                        ) : (
                          <span className="text-slate-400 text-[11px]">Running overtakes</span>
                        )}
                        <span className="text-[10px] text-slate-500 block">
                          Δ {ev.scheduled_time_diff_min}m headway
                        </span>
                      </td>

                      {/* Status */}
                      <td className="py-3 px-3">
                        <span
                          className={`px-2 py-0.5 rounded text-[10px] font-semibold border ${
                            isVerified
                              ? 'bg-emerald-950 text-emerald-300 border-emerald-800'
                              : 'bg-purple-950 text-purple-300 border-purple-800'
                          }`}
                        >
                          {ev.verification_status} ({Math.round(ev.confidence_score * 100)}%)
                        </span>
                      </td>

                      {/* Source */}
                      <td className="py-3 px-3 text-[11px] text-slate-400">
                        {ev.source_name || 'Working Timetable Precedence Engine'}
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
