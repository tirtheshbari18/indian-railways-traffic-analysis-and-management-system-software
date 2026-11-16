import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { StationYardEvent, Station, Train } from '../../types';
import {
  Warehouse, Plus, Filter, Clock, CheckCircle2,
  AlertCircle, X
} from 'lucide-react';

export const YardTrafficView: React.FC = () => {
  const [events, setEvents] = useState<StationYardEvent[]>([]);
  const [categories, setCategories] = useState<string[]>([]);
  const [stations, setStations] = useState<Station[]>([]);
  const [trains, setTrains] = useState<Train[]>([]);

  const [selectedStationId, setSelectedStationId] = useState<number | undefined>(undefined);
  const [selectedCategory, setSelectedCategory] = useState<string>('');
  const [loading, setLoading] = useState(true);

  // Modal
  const [showAddModal, setShowAddModal] = useState(false);
  const [formStationId, setFormStationId] = useState<number | undefined>(undefined);
  const [formTrainId, setFormTrainId] = useState<number | undefined>(undefined);
  const [formCategory, setFormCategory] = useState('Loop line traffic');
  const [formTrack, setFormTrack] = useState('Loop-1');
  const [formEntryTime, setFormEntryTime] = useState('08:30');
  const [formExitTime, setFormExitTime] = useState('08:50');
  const [formDuration, setFormDuration] = useState(20);
  const [formShunting, setFormShunting] = useState('');
  const [formError, setFormError] = useState<string | null>(null);

  const fetchCategoriesAndStations = async () => {
    try {
      const catData = await api.getYardCategories();
      setCategories(catData.categories);
      const stnData = await api.getStations();
      setStations(stnData);
      const trainData = await api.getTrains();
      setTrains(trainData);
    } catch (err) {
      console.error(err);
    }
  };

  const fetchYardEvents = async () => {
    setLoading(true);
    try {
      const data = await api.getYardEvents({
        station_id: selectedStationId,
        event_category: selectedCategory || undefined
      });
      setEvents(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCategoriesAndStations();
  }, []);

  useEffect(() => {
    fetchYardEvents();
  }, [selectedStationId, selectedCategory]);

  const handleCreateYardEvent = async (e: React.FormEvent) => {
    e.preventDefault();
    setFormError(null);
    if (!formStationId) {
      setFormError('Please select a valid station.');
      return;
    }

    try {
      await api.createYardEvent({
        station_id: formStationId,
        train_id: formTrainId || null,
        event_category: formCategory,
        track_number: formTrack,
        entry_time: formEntryTime,
        exit_time: formExitTime,
        duration_minutes: formDuration,
        shunting_details: formShunting || null,
        status: 'Completed',
        verification_status: 'Verified'
      });

      setShowAddModal(false);
      fetchYardEvents();
    } catch (err: any) {
      setFormError(err.message || 'Failed to register yard record');
    }
  };

  const categoryColorMap: Record<string, string> = {
    'Platform traffic': 'bg-sky-950 text-sky-300 border-sky-800',
    'Loop line traffic': 'bg-amber-950 text-amber-300 border-amber-800',
    'Yard traffic': 'bg-emerald-950 text-emerald-300 border-emerald-800',
    'Siding traffic': 'bg-indigo-950 text-indigo-300 border-indigo-800',
    'Through traffic': 'bg-slate-800 text-slate-300 border-slate-700',
    'Arrival traffic': 'bg-teal-950 text-teal-300 border-teal-800',
    'Departure traffic': 'bg-cyan-950 text-cyan-300 border-cyan-800',
    'Shunting records': 'bg-purple-950 text-purple-300 border-purple-800'
  };

  return (
    <div className="space-y-6">
      {/* Control Bar */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl p-4 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <Warehouse className="w-5 h-5 text-yellow-400" />
              <h2 className="text-base font-bold text-white uppercase tracking-wider">
                Station Yard & Track Infrastructure Traffic
              </h2>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Platform occupancy, loop line detentions, siding stabling, yard marshalling, and locomotive shunting records
            </p>
          </div>

          <div className="flex items-center space-x-3">
            <button
              onClick={() => {
                setFormError(null);
                setShowAddModal(true);
              }}
              className="flex items-center space-x-1.5 px-3.5 py-2 bg-yellow-600 hover:bg-yellow-500 text-slate-950 rounded-lg text-xs font-bold shadow-sm transition-colors"
            >
              <Plus className="w-4 h-4 text-slate-950" />
              <span>Register Yard / Platform Movement</span>
            </button>
          </div>
        </div>

        {/* Category Pills & Station Filter */}
        <div className="mt-4 pt-4 border-t border-slate-700/70 space-y-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs text-slate-400 font-semibold mr-1">Categories:</span>
            <button
              onClick={() => setSelectedCategory('')}
              className={`px-3 py-1 rounded-full text-xs font-medium border transition-colors ${
                selectedCategory === ''
                  ? 'bg-yellow-500 text-slate-950 border-yellow-400 font-bold'
                  : 'bg-slate-900/60 text-slate-300 border-slate-700 hover:bg-slate-800'
              }`}
            >
              All Categories
            </button>
            {categories.map((cat) => {
              const isActive = selectedCategory === cat;
              return (
                <button
                  key={cat}
                  onClick={() => setSelectedCategory(cat)}
                  className={`px-3 py-1 rounded-full text-xs font-medium border transition-colors ${
                    isActive
                      ? 'bg-yellow-500 text-slate-950 border-yellow-400 font-bold'
                      : 'bg-slate-900/60 text-slate-300 border-slate-700 hover:bg-slate-800'
                  }`}
                >
                  {cat}
                </button>
              );
            })}
          </div>

          <div className="flex items-center space-x-2 text-xs">
            <label className="text-slate-400 font-medium">Filter Station:</label>
            <select
              value={selectedStationId || ''}
              onChange={(e) => setSelectedStationId(e.target.value ? Number(e.target.value) : undefined)}
              className="bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-yellow-500 max-w-xs"
            >
              <option value="">All Verified Stations</option>
              {stations.map((s) => (
                <option key={s.id} value={s.id}>{s.name} ({s.code}) - {s.category}</option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Events Table */}
      <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <span className="font-bold text-white text-sm">Station Track & Yard Records</span>
            <span className="text-xs px-2 py-0.5 rounded bg-yellow-950 text-yellow-300 border border-yellow-800">
              {events.length} Records
            </span>
          </div>
          <span className="text-xs text-slate-400">
            Station Sequence Ordering & Line Assignment Integrity
          </span>
        </div>

        <div className="overflow-x-auto border border-slate-700/80 rounded-lg">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-900/90 text-slate-400 uppercase text-[10px] font-semibold border-b border-slate-700">
              <tr>
                <th className="py-3 px-3">Station</th>
                <th className="py-3 px-3">Category</th>
                <th className="py-3 px-3">Track / Line</th>
                <th className="py-3 px-3">Time Window</th>
                <th className="py-3 px-3">Duration</th>
                <th className="py-3 px-3">Associated Train / Rake</th>
                <th className="py-3 px-3">Shunting & Yard Operation Details</th>
                <th className="py-3 px-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-700/60 text-slate-300">
              {events.length === 0 ? (
                <tr>
                  <td colSpan={8} className="py-8 text-center text-slate-500">
                    No yard traffic records matching the selected category and station.
                  </td>
                </tr>
              ) : (
                events.map((ev) => {
                  const badgeStyle = categoryColorMap[ev.event_category] || 'bg-slate-800 text-slate-300';
                  return (
                    <tr key={ev.id} className="hover:bg-slate-700/30 transition-colors">
                      <td className="py-3 px-3 font-semibold text-white">
                        <span className="font-mono text-sky-400 font-bold block">{ev.station_code}</span>
                        <span className="text-[11px] text-slate-400">{ev.station_name}</span>
                      </td>

                      <td className="py-3 px-3">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-semibold border ${badgeStyle}`}>
                          {ev.event_category}
                        </span>
                      </td>

                      <td className="py-3 px-3 font-mono font-bold text-slate-200">
                        {ev.track_number}
                      </td>

                      <td className="py-3 px-3 font-mono">
                        {ev.entry_time} → {ev.exit_time}
                      </td>

                      <td className="py-3 px-3">
                        <span className="flex items-center space-x-1 text-slate-300">
                          <Clock className="w-3.5 h-3.5 text-amber-400" />
                          <span>{ev.duration_minutes} min</span>
                        </span>
                      </td>

                      <td className="py-3 px-3">
                        {ev.train_number ? (
                          <div>
                            <span className="font-mono font-bold text-sky-300">{ev.train_number}</span>
                            <span className="text-[11px] text-slate-400 block truncate max-w-[150px]">{ev.train_name}</span>
                          </div>
                        ) : (
                          <span className="text-slate-500 italic">Locomotive / Wagon Transfer</span>
                        )}
                      </td>

                      <td className="py-3 px-3 text-[11px] text-slate-300 max-w-xs">
                        {ev.shunting_details || 'Routine station yard line dwell.'}
                      </td>

                      <td className="py-3 px-3">
                        <span className="flex items-center space-x-1 text-emerald-400 font-medium">
                          <CheckCircle2 className="w-3.5 h-3.5" />
                          <span>{ev.verification_status}</span>
                        </span>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal: Register Yard Record */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4">
          <div className="bg-slate-900 border border-slate-700 rounded-xl max-w-lg w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-base font-bold text-white">Register Station Yard / Platform Movement</h3>
              <button onClick={() => setShowAddModal(false)} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>

            {formError && (
              <div className="bg-rose-950/80 border border-rose-800 text-rose-300 p-2.5 rounded-lg text-xs flex items-center space-x-2">
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                <span>{formError}</span>
              </div>
            )}

            <form onSubmit={handleCreateYardEvent} className="space-y-4 text-xs">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-slate-300 block mb-1">Station</label>
                  <select
                    required
                    value={formStationId || ''}
                    onChange={(e) => setFormStationId(Number(e.target.value))}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  >
                    <option value="">Select Station</option>
                    {stations.map(s => (
                      <option key={s.id} value={s.id}>{s.name} ({s.code})</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">Traffic Category</label>
                  <select
                    value={formCategory}
                    onChange={(e) => setFormCategory(e.target.value)}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  >
                    {categories.map(c => (
                      <option key={c} value={c}>{c}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-slate-300 block mb-1">Track / Line Number</label>
                  <input
                    type="text"
                    required
                    value={formTrack}
                    onChange={(e) => setFormTrack(e.target.value)}
                    placeholder="PF-1, Loop-3, Siding 2"
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white font-mono"
                  />
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">Associated Train (Optional)</label>
                  <select
                    value={formTrainId || ''}
                    onChange={(e) => setFormTrainId(e.target.value ? Number(e.target.value) : undefined)}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  >
                    <option value="">None (Shunting / Light Engine)</option>
                    {trains.map(t => (
                      <option key={t.id} value={t.id}>{t.train_number} - {t.train_name}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div>
                  <label className="text-slate-300 block mb-1">Entry Time (HH:MM)</label>
                  <input
                    type="text"
                    required
                    value={formEntryTime}
                    onChange={(e) => setFormEntryTime(e.target.value)}
                    placeholder="08:30"
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white font-mono"
                  />
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">Exit Time (HH:MM)</label>
                  <input
                    type="text"
                    required
                    value={formExitTime}
                    onChange={(e) => setFormExitTime(e.target.value)}
                    placeholder="08:50"
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white font-mono"
                  />
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">Duration (Mins)</label>
                  <input
                    type="number"
                    required
                    value={formDuration}
                    onChange={(e) => setFormDuration(Number(e.target.value))}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  />
                </div>
              </div>

              <div>
                <label className="text-slate-300 block mb-1">Shunting / Operation Notes</label>
                <textarea
                  rows={2}
                  value={formShunting}
                  onChange={(e) => setFormShunting(e.target.value)}
                  placeholder="Detained on loop line to grant precedence..."
                  className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                />
              </div>

              <div className="flex justify-end space-x-3 pt-3 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-yellow-600 hover:bg-yellow-500 text-slate-950 font-bold rounded-lg"
                >
                  Save Record
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
