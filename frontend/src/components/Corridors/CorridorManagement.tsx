import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { Corridor, Station, RailwayZone } from '../../types';
import {
  Layers, Plus, Download, Edit3, MapPin, Gauge,
  Train, ChevronRight, X
} from 'lucide-react';

export const CorridorManagement: React.FC = () => {
  const [corridors, setCorridors] = useState<Corridor[]>([]);
  const [selectedCorridor, setSelectedCorridor] = useState<Corridor | null>(null);
  const [allStations, setAllStations] = useState<Station[]>([]);
  const [zones, setZones] = useState<RailwayZone[]>([]);
  const [loading, setLoading] = useState(true);

  // Modals
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showAddStationModal, setShowAddStationModal] = useState(false);
  const [showEditModal, setShowEditModal] = useState(false);

  // New corridor form
  const [newCode, setNewCode] = useState('');
  const [newName, setNewName] = useState('');
  const [newZoneId, setNewZoneId] = useState<number | undefined>(undefined);
  const [newOriginId, setNewOriginId] = useState<number | undefined>(undefined);
  const [newDestId, setNewDestId] = useState<number | undefined>(undefined);
  const [newDist, setNewDist] = useState<number>(100.0);
  const [newLineType, setNewLineType] = useState('Double Broad Gauge 25kV AC');
  const [newSpeed, setNewSpeed] = useState<number>(130);
  const [newDesc, setNewDesc] = useState('');

  // Add station form
  const [addStationId, setAddStationId] = useState<number | undefined>(undefined);
  const [addSequence, setAddSequence] = useState<number>(1);
  const [addDistance, setAddDistance] = useState<number>(0);

  const fetchCorridors = async () => {
    setLoading(true);
    try {
      const data = await api.getCorridors();
      setCorridors(data);
      if (data.length > 0 && !selectedCorridor) {
        loadCorridorDetail(data[0].id);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const loadCorridorDetail = async (id: number) => {
    try {
      const data = await api.getCorridor(id);
      setSelectedCorridor(data);
      if (data.corridor_stations && data.corridor_stations.length > 0) {
        setAddSequence(data.corridor_stations.length + 1);
        const lastStn = data.corridor_stations[data.corridor_stations.length - 1];
        setAddDistance(Math.round(lastStn.distance_from_origin_km + 20));
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchStationsAndZones = async () => {
    try {
      const stns = await api.getStations();
      setAllStations(stns);
      const filters = await api.getDashboardFilters();
      setZones(filters.zones);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchCorridors();
    fetchStationsAndZones();
  }, []);

  const handleCreateCorridor = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newOriginId || !newDestId) return;

    try {
      await api.createCorridor({
        code: newCode.toUpperCase(),
        name: newName,
        zone_id: newZoneId,
        origin_station_id: newOriginId,
        destination_station_id: newDestId,
        total_distance_km: newDist,
        line_type: newLineType,
        max_permissible_speed: newSpeed,
        description: newDesc
      });
      setShowCreateModal(false);
      fetchCorridors();
    } catch (err: any) {
      alert(`Failed to create corridor: ${err.message}`);
    }
  };

  const handleAddStation = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCorridor || !addStationId) return;

    try {
      await api.addStationToCorridor(
        selectedCorridor.id,
        addStationId,
        addSequence,
        addDistance
      );
      setShowAddStationModal(false);
      loadCorridorDetail(selectedCorridor.id);
    } catch (err: any) {
      alert(`Failed to add station: ${err.message}`);
    }
  };

  const handleExportCsv = (corridorId: number) => {
    window.open(`/api/v1/corridors/${corridorId}/export-csv`, '_blank');
  };

  return (
    <div className="space-y-6">
      {/* Header and Action */}
      <div className="flex flex-wrap items-center justify-between gap-4 bg-slate-800/80 border border-slate-700/80 rounded-xl p-4">
        <div>
          <div className="flex items-center space-x-2">
            <Layers className="w-5 h-5 text-sky-400" />
            <h2 className="text-base font-bold text-white uppercase tracking-wider">
              Railway Corridor Infrastructure Management
            </h2>
          </div>
          <p className="text-xs text-slate-400 mt-0.5">
            Geographical route sequencing, station milestones, platform allocations, and speed limit governance
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={() => setShowCreateModal(true)}
            className="flex items-center space-x-1.5 px-3.5 py-2 bg-sky-600 hover:bg-sky-500 text-white rounded-lg text-xs font-semibold shadow-sm transition-colors"
          >
            <Plus className="w-4 h-4" />
            <span>Create Railway Corridor</span>
          </button>
        </div>
      </div>

      {/* Main Grid: Corridor Selector / List & Details */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Corridor List (4 cols) */}
        <div className="lg:col-span-4 space-y-3">
          <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider px-1">
            Registered Corridors ({corridors.length})
          </h3>
          <div className="space-y-2">
            {corridors.map((c) => {
              const isSelected = selectedCorridor?.id === c.id;
              return (
                <div
                  key={c.id}
                  onClick={() => loadCorridorDetail(c.id)}
                  className={`p-3.5 rounded-xl border cursor-pointer transition-all ${
                    isSelected
                      ? 'bg-slate-800 border-sky-500 shadow-md'
                      : 'bg-slate-800/50 border-slate-700/70 hover:bg-slate-800 hover:border-slate-600'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-white text-sm">{c.name}</span>
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-sky-950 text-sky-400 border border-sky-800">
                      {c.code}
                    </span>
                  </div>
                  <div className="mt-2 flex items-center justify-between text-xs text-slate-400">
                    <span>{c.total_distance_km} km</span>
                    <span className="text-amber-400 font-medium">MPS: {c.max_permissible_speed} km/h</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Right Column: Selected Corridor Detailed Sequence (8 cols) */}
        <div className="lg:col-span-8">
          {selectedCorridor ? (
            <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm space-y-5">
              {/* Corridor Header Info */}
              <div className="flex flex-wrap items-center justify-between gap-4 pb-4 border-b border-slate-700/80">
                <div>
                  <div className="flex items-center space-x-2">
                    <h3 className="text-lg font-bold text-white">{selectedCorridor.name}</h3>
                    <span className="bg-slate-700 text-slate-200 text-xs px-2 py-0.5 rounded">
                      {selectedCorridor.code}
                    </span>
                  </div>
                  <p className="text-xs text-slate-400 mt-1 max-w-xl">
                    {selectedCorridor.description || 'Indian Railways trunk route corridor.'}
                  </p>
                  <div className="mt-2 flex flex-wrap gap-4 text-xs text-slate-300">
                    <span className="flex items-center space-x-1">
                      <Gauge className="w-3.5 h-3.5 text-amber-400" />
                      <span>Speed Limit: <b>{selectedCorridor.max_permissible_speed} km/h</b></span>
                    </span>
                    <span className="flex items-center space-x-1">
                      <Layers className="w-3.5 h-3.5 text-sky-400" />
                      <span>{selectedCorridor.line_type}</span>
                    </span>
                  </div>
                </div>

                <div className="flex items-center space-x-2">
                  <button
                    onClick={() => handleExportCsv(selectedCorridor.id)}
                    className="flex items-center space-x-1.5 px-3 py-1.5 bg-slate-700 hover:bg-slate-600 text-white rounded-lg text-xs font-medium"
                    title="Export stations to CSV"
                  >
                    <Download className="w-3.5 h-3.5 text-sky-400" />
                    <span>Export CSV</span>
                  </button>
                  <button
                    onClick={() => setShowAddStationModal(true)}
                    className="flex items-center space-x-1.5 px-3 py-1.5 bg-sky-600 hover:bg-sky-500 text-white rounded-lg text-xs font-medium"
                  >
                    <Plus className="w-3.5 h-3.5" />
                    <span>Add Station</span>
                  </button>
                </div>
              </div>

              {/* Station Route Sequence Table */}
              <div>
                <div className="flex items-center justify-between mb-3">
                  <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
                    Geographical Sequence of Intermediate Stations ({selectedCorridor.corridor_stations?.length || 0})
                  </h4>
                  <span className="text-[11px] text-slate-400">
                    Total Span: {selectedCorridor.total_distance_km} KM
                  </span>
                </div>

                <div className="overflow-x-auto border border-slate-700/80 rounded-lg">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-slate-900/90 text-slate-400 uppercase text-[10px] font-semibold border-b border-slate-700">
                      <tr>
                        <th className="py-2.5 px-3">Seq</th>
                        <th className="py-2.5 px-3">Station Code</th>
                        <th className="py-2.5 px-3">Station Name</th>
                        <th className="py-2.5 px-3">Distance (KM)</th>
                        <th className="py-2.5 px-3">Inter-Dist</th>
                        <th className="py-2.5 px-3">Platforms</th>
                        <th className="py-2.5 px-3">Tracks</th>
                        <th className="py-2.5 px-3">Coordinates</th>
                        <th className="py-2.5 px-3">Zone/Div</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-700/60 text-slate-300">
                      {selectedCorridor.corridor_stations?.map((cs) => {
                        const stn = cs.station;
                        return (
                          <tr key={cs.id} className="hover:bg-slate-700/30 transition-colors">
                            <td className="py-2.5 px-3 font-bold text-sky-400">{cs.sequence_number}</td>
                            <td className="py-2.5 px-3 font-mono font-bold text-white bg-slate-900/40">{stn?.code}</td>
                            <td className="py-2.5 px-3 font-medium text-slate-100">{stn?.name}</td>
                            <td className="py-2.5 px-3 font-semibold text-slate-200">{cs.distance_from_origin_km} km</td>
                            <td className="py-2.5 px-3 text-slate-400">{cs.inter_station_distance_km} km</td>
                            <td className="py-2.5 px-3">
                              <span className="px-2 py-0.5 rounded bg-slate-700 text-sky-300 font-medium">
                                {stn?.number_of_platforms} PF
                              </span>
                            </td>
                            <td className="py-2.5 px-3 text-slate-400">{stn?.number_of_tracks} Lines</td>
                            <td className="py-2.5 px-3 text-[11px] font-mono text-slate-400">
                              {stn?.latitude.toFixed(4)}, {stn?.longitude.toFixed(4)}
                            </td>
                            <td className="py-2.5 px-3 text-[11px] text-slate-400">
                              {stn?.zone_code || 'WR'} / {stn?.division_code || 'MMCT'}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          ) : (
            <div className="bg-slate-800/50 border border-slate-700/70 rounded-xl p-12 text-center text-slate-400">
              Select a corridor on the left to inspect its station sequence and infrastructure attributes.
            </div>
          )}
        </div>
      </div>

      {/* Modal: Create Corridor */}
      {showCreateModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4">
          <div className="bg-slate-900 border border-slate-700 rounded-xl max-w-lg w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-base font-bold text-white">Create New Railway Corridor</h3>
              <button onClick={() => setShowCreateModal(false)} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleCreateCorridor} className="space-y-4 text-xs">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-slate-300 block mb-1">Corridor Code (e.g. MMCT-ADI)</label>
                  <input
                    type="text"
                    required
                    value={newCode}
                    onChange={(e) => setNewCode(e.target.value)}
                    placeholder="MMCT-ADI"
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  />
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">Corridor Name</label>
                  <input
                    type="text"
                    required
                    value={newName}
                    onChange={(e) => setNewName(e.target.value)}
                    placeholder="Mumbai Central – Ahmedabad"
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-slate-300 block mb-1">Origin Station</label>
                  <select
                    required
                    value={newOriginId || ''}
                    onChange={(e) => setNewOriginId(Number(e.target.value))}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  >
                    <option value="">Select Origin</option>
                    {allStations.map(s => (
                      <option key={s.id} value={s.id}>{s.name} ({s.code})</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">Destination Station</label>
                  <select
                    required
                    value={newDestId || ''}
                    onChange={(e) => setNewDestId(Number(e.target.value))}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  >
                    <option value="">Select Destination</option>
                    {allStations.map(s => (
                      <option key={s.id} value={s.id}>{s.name} ({s.code})</option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div>
                  <label className="text-slate-300 block mb-1">Total Distance (km)</label>
                  <input
                    type="number"
                    step="0.1"
                    required
                    value={newDist}
                    onChange={(e) => setNewDist(Number(e.target.value))}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  />
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">Max Speed (MPS)</label>
                  <input
                    type="number"
                    required
                    value={newSpeed}
                    onChange={(e) => setNewSpeed(Number(e.target.value))}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  />
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">Railway Zone</label>
                  <select
                    value={newZoneId || ''}
                    onChange={(e) => setNewZoneId(e.target.value ? Number(e.target.value) : undefined)}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  >
                    <option value="">Select Zone</option>
                    {zones.map(z => (
                      <option key={z.id} value={z.id}>{z.code} – {z.name}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div>
                <label className="text-slate-300 block mb-1">Description / Infrastructure Notes</label>
                <textarea
                  rows={2}
                  value={newDesc}
                  onChange={(e) => setNewDesc(e.target.value)}
                  placeholder="High density golden corridor..."
                  className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                />
              </div>

              <div className="flex justify-end space-x-3 pt-3 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-sky-600 hover:bg-sky-500 text-white font-semibold rounded-lg"
                >
                  Create Corridor
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal: Add Station to Corridor */}
      {showAddStationModal && selectedCorridor && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4">
          <div className="bg-slate-900 border border-slate-700 rounded-xl max-w-md w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-base font-bold text-white">Add Station to {selectedCorridor.name}</h3>
              <button onClick={() => setShowAddStationModal(false)} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleAddStation} className="space-y-4 text-xs">
              <div>
                <label className="text-slate-300 block mb-1">Station</label>
                <select
                  required
                  value={addStationId || ''}
                  onChange={(e) => setAddStationId(Number(e.target.value))}
                  className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                >
                  <option value="">Select Station</option>
                  {allStations.map(s => (
                    <option key={s.id} value={s.id}>{s.name} ({s.code}) - {s.category}</option>
                  ))}
                </select>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-slate-300 block mb-1">Sequence Number</label>
                  <input
                    type="number"
                    required
                    value={addSequence}
                    onChange={(e) => setAddSequence(Number(e.target.value))}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  />
                </div>
                <div>
                  <label className="text-slate-300 block mb-1">Distance From Origin (KM)</label>
                  <input
                    type="number"
                    step="0.1"
                    required
                    value={addDistance}
                    onChange={(e) => setAddDistance(Number(e.target.value))}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2 text-white"
                  />
                </div>
              </div>

              <div className="flex justify-end space-x-3 pt-3 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setShowAddStationModal(false)}
                  className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-sky-600 hover:bg-sky-500 text-white font-semibold rounded-lg"
                >
                  Add Station
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
