import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { Train, Station } from '../../types';
import {
  Train as TrainIcon, Search, Plus, Filter,
  Clock, Gauge, Calendar, X, AlertCircle
} from 'lucide-react';

export const TrainDatabase: React.FC = () => {
  const [trains, setTrains] = useState<Train[]>([]);
  const [selectedTrain, setSelectedTrain] = useState<Train | null>(null);
  const [stations, setStations] = useState<Station[]>([]);
  const [search, setSearch] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string>('');
  const [loading, setLoading] = useState(true);

  // Modal
  const [showAddModal, setShowAddModal] = useState(false);
  const [formNumber, setFormNumber] = useState('');
  const [formName, setFormName] = useState('');
  const [formCategory, setFormCategory] = useState('Superfast');
  const [formOriginId, setFormOriginId] = useState<number | undefined>(undefined);
  const [formDestId, setFormDestId] = useState<number | undefined>(undefined);
  const [formDays, setFormDays] = useState('1111111');
  const [formSpeed, setFormSpeed] = useState(90.0);
  const [formMaxSpeed, setFormMaxSpeed] = useState(130);
  const [formRake, setFormRake] = useState('LHB');
  const [formError, setFormError] = useState<string | null>(null);

  const fetchTrains = async () => {
    setLoading(true);
    try {
      const data = await api.getTrains({
        category: selectedCategory || undefined,
        search: search || undefined
      });
      setTrains(data);
      if (data.length > 0 && !selectedTrain) {
        setSelectedTrain(data[0]);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const fetchStations = async () => {
    try {
      const stns = await api.getStations();
      setStations(stns);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchStations();
  }, []);

  useEffect(() => {
    fetchTrains();
  }, [selectedCategory, search]);

  const handleCreateTrain = async (e: React.FormEvent) => {
    e.preventDefault();
    setFormError(null);
    if (!formOriginId || !formDestId) {
      setFormError('Please select valid origin and destination stations.');
      return;
    }

    try {
      const created = await api.createTrain({
        train_number: formNumber.trim(),
        train_name: formName.trim(),
        train_category: formCategory,
        origin_station_id: formOriginId,
        destination_station_id: formDestId,
        operating_days: formDays,
        scheduled_speed_kmh: formSpeed,
        max_speed_kmh: formMaxSpeed,
        rake_type: formRake,
        priority: formCategory === 'Vande Bharat' || formCategory === 'Rajdhani' ? 1 : 3
      });

      setShowAddModal(false);
      setFormNumber('');
      setFormName('');
      fetchTrains();
      setSelectedTrain(created);
    } catch (err: any) {
      setFormError(err.message || 'Failed to create train record');
    }
  };

  const dayNames = ['M', 'T', 'W', 'T', 'F', 'S', 'S'];

  const categoryBadgeColors: Record<string, string> = {
    'Vande Bharat': 'bg-indigo-950 text-indigo-300 border-indigo-700',
    'Rajdhani': 'bg-red-950 text-red-300 border-red-700',
    'Shatabdi': 'bg-sky-950 text-sky-300 border-sky-700',
    'Superfast': 'bg-emerald-950 text-emerald-300 border-emerald-700',
    'Mail/Express': 'bg-amber-950 text-amber-300 border-amber-700',
    'Freight': 'bg-yellow-950 text-yellow-300 border-yellow-700',
    'Passenger': 'bg-purple-950 text-purple-300 border-purple-700'
  };

  return (
    <div className="space-y-6">
      {/* Search & Actions Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 bg-slate-800/80 border border-slate-700/80 rounded-xl p-4">
        <div className="flex items-center space-x-3 flex-1 min-w-[280px]">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              placeholder="Search by train number or name (e.g. 20901, Vande Bharat, Rajdhani)..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-3 py-1.5 bg-slate-900 border border-slate-700 rounded-lg text-xs text-white placeholder-slate-500 focus:outline-none focus:border-sky-500"
            />
          </div>

          <div className="flex items-center space-x-1.5">
            <Filter className="w-4 h-4 text-slate-400" />
            <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="bg-slate-900 border border-slate-700 text-xs rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-sky-500"
            >
              <option value="">All Categories</option>
              <option value="Vande Bharat">Vande Bharat</option>
              <option value="Rajdhani">Rajdhani</option>
              <option value="Shatabdi">Shatabdi</option>
              <option value="Superfast">Superfast</option>
              <option value="Mail/Express">Mail/Express</option>
              <option value="Freight">Freight</option>
            </select>
          </div>
        </div>

        <button
          onClick={() => {
            setFormError(null);
            setShowAddModal(true);
          }}
          className="flex items-center space-x-1.5 px-3.5 py-2 bg-sky-600 hover:bg-sky-500 text-white rounded-lg text-xs font-semibold shadow-sm transition-colors"
        >
          <Plus className="w-4 h-4" />
          <span>Register Master Train</span>
        </button>
      </div>

      {/* Main Grid: Train List (5 cols) & Stop Sequence (7 cols) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Train List */}
        <div className="lg:col-span-5 space-y-2">
          <div className="flex items-center justify-between px-1">
            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider">
              Train Master Database ({trains.length})
            </h3>
            <span className="text-[11px] text-slate-500">Duplicate Check Active</span>
          </div>

          <div className="space-y-2 max-h-[640px] overflow-y-auto pr-1">
            {trains.map((t) => {
              const isSelected = selectedTrain?.id === t.id;
              const badgeStyle = categoryBadgeColors[t.train_category] || 'bg-slate-800 text-slate-300';
              return (
                <div
                  key={t.id}
                  onClick={() => setSelectedTrain(t)}
                  className={`p-3.5 rounded-xl border cursor-pointer transition-all ${
                    isSelected
                      ? 'bg-slate-800 border-sky-500 shadow-md'
                      : 'bg-slate-800/40 border-slate-700/60 hover:bg-slate-800/80 hover:border-slate-600'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <span className="font-mono text-xs font-bold text-sky-400 bg-sky-950/80 px-2 py-0.5 rounded border border-sky-800">
                        {t.train_number}
                      </span>
                      <span className={`text-[10px] font-semibold px-2 py-0.5 rounded border ${badgeStyle}`}>
                        {t.train_category}
                      </span>
                    </div>
                    <span className="text-xs text-amber-400 font-semibold">{t.scheduled_speed_kmh} km/h</span>
                  </div>

                  <div className="mt-1.5 font-semibold text-white text-xs line-clamp-1">
                    {t.train_name}
                  </div>

                  <div className="mt-2 flex items-center justify-between text-[11px] text-slate-400">
                    <span>{t.origin_code} → {t.destination_code}</span>
                    <div className="flex space-x-1">
                      {dayNames.map((d, i) => {
                        const active = t.operating_days[i] === '1';
                        return (
                          <span
                            key={i}
                            className={`w-4 h-4 flex items-center justify-center rounded text-[9px] font-bold ${
                              active ? 'bg-sky-700 text-white' : 'bg-slate-900 text-slate-600'
                            }`}
                          >
                            {d}
                          </span>
                        );
                      })}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Selected Train Schedule and Halts */}
        <div className="lg:col-span-7">
          {selectedTrain ? (
            <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm space-y-5">
              <div className="border-b border-slate-700/80 pb-4">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="flex items-center space-x-2">
                      <span className="font-mono text-sm font-bold text-sky-400 bg-sky-950 px-2.5 py-0.5 rounded border border-sky-800">
                        {selectedTrain.train_number}
                      </span>
                      <h3 className="text-base font-bold text-white">{selectedTrain.train_name}</h3>
                    </div>
                    <p className="text-xs text-slate-400 mt-1">
                      Route: {selectedTrain.origin_name} ({selectedTrain.origin_code}) to {selectedTrain.destination_name} ({selectedTrain.destination_code})
                    </p>
                  </div>
                  <span className={`text-xs font-semibold px-2.5 py-1 rounded border ${categoryBadgeColors[selectedTrain.train_category] || ''}`}>
                    {selectedTrain.train_category}
                  </span>
                </div>

                <div className="mt-3 grid grid-cols-3 gap-3 text-xs bg-slate-900/60 p-3 rounded-lg border border-slate-700/60">
                  <div>
                    <span className="text-slate-400 block text-[10px]">Rake Composition:</span>
                    <span className="text-white font-medium">{selectedTrain.rake_type}</span>
                  </div>
                  <div>
                    <span className="text-slate-400 block text-[10px]">Scheduled Speed:</span>
                    <span className="text-amber-400 font-bold">{selectedTrain.scheduled_speed_kmh} km/h (MPS {selectedTrain.max_speed_kmh})</span>
                  </div>
                  <div>
                    <span className="text-slate-400 block text-[10px]">Service Priority:</span>
                    <span className="text-sky-300 font-medium">Rank {selectedTrain.priority} (1=Highest)</span>
                  </div>
                </div>
              </div>

              {/* Stops Table */}
              <div>
                <div className="flex items-center justify-between mb-3">
                  <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
                    Working Timetable Intermediate Stops & Passing Profile ({selectedTrain.stops?.length || 0})
                  </h4>
                  <span className="text-[11px] text-slate-400">
                    Source: WTT Master Schedule
                  </span>
                </div>

                <div className="overflow-x-auto border border-slate-700/80 rounded-lg">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-slate-900/90 text-slate-400 uppercase text-[10px] font-semibold border-b border-slate-700">
                      <tr>
                        <th className="py-2.5 px-3">Seq</th>
                        <th className="py-2.5 px-3">Station</th>
                        <th className="py-2.5 px-3">Arrival</th>
                        <th className="py-2.5 px-3">Departure</th>
                        <th className="py-2.5 px-3">Halt</th>
                        <th className="py-2.5 px-3">Platform</th>
                        <th className="py-2.5 px-3">Profile</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-700/60 text-slate-300">
                      {selectedTrain.stops?.map((s) => (
                        <tr key={s.id} className="hover:bg-slate-700/30 transition-colors">
                          <td className="py-2.5 px-3 font-bold text-sky-400">{s.sequence_number}</td>
                          <td className="py-2.5 px-3 font-medium text-white">
                            <span className="font-mono font-bold text-sky-300">{s.station_code}</span> – {s.station_name}
                          </td>
                          <td className="py-2.5 px-3 font-mono">{s.arrival_time || 'Origin'}</td>
                          <td className="py-2.5 px-3 font-mono">{s.departure_time || 'Terminal'}</td>
                          <td className="py-2.5 px-3">
                            {s.halt_duration_minutes > 0 ? (
                              <span className="px-2 py-0.5 rounded bg-amber-950 text-amber-300 border border-amber-800 font-semibold">
                                {s.halt_duration_minutes} min
                              </span>
                            ) : (
                              <span className="text-slate-500">--</span>
                            )}
                          </td>
                          <td className="py-2.5 px-3 font-mono text-slate-200">PF-{s.platform_number || '1'}</td>
                          <td className="py-2.5 px-3">
                            {s.halt_duration_minutes > 0 ? (
                              <span className="text-emerald-400 font-medium">Scheduled Stop</span>
                            ) : (
                              <span className="text-slate-400">Through Pass</span>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          ) : (
            <div className="bg-slate-800/40 border border-slate-700/60 rounded-xl p-12 text-center text-slate-400">
              Select a train on the left to review its working timetable and intermediate station stop sequence.
            </div>
          )}
        </div>
      </div>

      {/* Modal: Register Train */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4">
          <div className="bg-slate-900 border border-slate-700 rounded-xl max-w-lg w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-base font-bold text-white">Register Master Train Record</h3>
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

            <form onSubmit={handleCreateTrain} className="space-y-4 text-xs">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-slate-300 block mb-1">Train Number (Unique)</label>
                  <input
                    type="text"
                    required
                    value={formNumber}
                    onChange={(e) => setFormNumber(e.target.value)}
                    placeholder="e.g. 12953"
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white font-mono"
                  />
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">Train Name</label>
                  <input
                    type="text"
                    required
                    value={formName}
                    onChange={(e) => setFormName(e.target.value)}
                    placeholder="August Kranti Rajdhani Express"
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-slate-300 block mb-1">Category</label>
                  <select
                    value={formCategory}
                    onChange={(e) => setFormCategory(e.target.value)}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  >
                    <option value="Vande Bharat">Vande Bharat</option>
                    <option value="Rajdhani">Rajdhani</option>
                    <option value="Shatabdi">Shatabdi</option>
                    <option value="Superfast">Superfast</option>
                    <option value="Mail/Express">Mail/Express</option>
                    <option value="Passenger">Passenger</option>
                    <option value="Freight">Freight</option>
                  </select>
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">Rake Type</label>
                  <input
                    type="text"
                    value={formRake}
                    onChange={(e) => setFormRake(e.target.value)}
                    placeholder="LHB / ICF / Trainset-18"
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-slate-300 block mb-1">Origin Station</label>
                  <select
                    required
                    value={formOriginId || ''}
                    onChange={(e) => setFormOriginId(Number(e.target.value))}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  >
                    <option value="">Select Origin</option>
                    {stations.map(s => (
                      <option key={s.id} value={s.id}>{s.name} ({s.code})</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">Destination Station</label>
                  <select
                    required
                    value={formDestId || ''}
                    onChange={(e) => setFormDestId(Number(e.target.value))}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  >
                    <option value="">Select Destination</option>
                    {stations.map(s => (
                      <option key={s.id} value={s.id}>{s.name} ({s.code})</option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div>
                  <label className="text-slate-300 block mb-1">Speed (km/h)</label>
                  <input
                    type="number"
                    required
                    value={formSpeed}
                    onChange={(e) => setFormSpeed(Number(e.target.value))}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  />
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">MPS (km/h)</label>
                  <input
                    type="number"
                    required
                    value={formMaxSpeed}
                    onChange={(e) => setFormMaxSpeed(Number(e.target.value))}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  />
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">Days Mask (M-S)</label>
                  <input
                    type="text"
                    maxLength={7}
                    value={formDays}
                    onChange={(e) => setFormDays(e.target.value)}
                    placeholder="1111111"
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white font-mono"
                  />
                </div>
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
                  className="px-4 py-2 bg-sky-600 hover:bg-sky-500 text-white font-semibold rounded-lg"
                >
                  Save Train Record
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
