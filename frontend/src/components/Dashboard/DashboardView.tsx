import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { DashboardStats, RailwayZone, RailwayDivision, Corridor } from '../../types';
import {
  Train, GitMerge, GitBranch, Warehouse,
  Activity, CheckCircle, AlertTriangle, Layers,
  Compass, ArrowRight, ShieldCheck, RefreshCw
} from 'lucide-react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

interface DashboardViewProps {
  onNavigateTab: (tab: string, corridorId?: number) => void;
}

export const DashboardView: React.FC<DashboardViewProps> = ({ onNavigateTab }) => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [zones, setZones] = useState<RailwayZone[]>([]);
  const [divisions, setDivisions] = useState<RailwayDivision[]>([]);
  const [corridors, setCorridors] = useState<Corridor[]>([]);

  const [selectedZone, setSelectedZone] = useState<number | undefined>(undefined);
  const [selectedDivision, setSelectedDivision] = useState<number | undefined>(undefined);
  const [selectedCorridor, setSelectedCorridor] = useState<number | undefined>(undefined);
  const [loading, setLoading] = useState(true);

  const fetchFilters = async () => {
    try {
      const data = await api.getDashboardFilters();
      setZones(data.zones);
      setDivisions(data.divisions);
      setCorridors(data.corridors);
    } catch (err) {
      console.error('Failed to load filters', err);
    }
  };

  const fetchStats = async () => {
    setLoading(true);
    try {
      const data = await api.getDashboardStats({
        zone_id: selectedZone,
        division_id: selectedDivision,
        corridor_id: selectedCorridor
      });
      setStats(data);
    } catch (err) {
      console.error('Failed to load dashboard stats', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchFilters();
  }, []);

  useEffect(() => {
    fetchStats();
  }, [selectedZone, selectedDivision, selectedCorridor]);

  const filteredDivisions = selectedZone
    ? divisions.filter(d => d.zone_id === selectedZone)
    : divisions;

  const filteredCorridors = selectedZone
    ? corridors.filter(c => c.zone_id === selectedZone)
    : corridors;

  const categoryColors: Record<string, string> = {
    'Vande Bharat': '#6366f1',
    'Rajdhani': '#ef4444',
    'Shatabdi': '#0ea5e9',
    'Superfast': '#10b981',
    'Mail/Express': '#f59e0b',
    'Freight': '#854d0e',
    'Passenger': '#8b5cf6'
  };

  const pieData = stats
    ? Object.entries(stats.train_category_distribution).map(([name, value]) => ({
        name,
        value,
        color: categoryColors[name] || '#94a3b8'
      }))
    : [];

  return (
    <div className="space-y-6">
      {/* Top Filter Bar */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl p-4 shadow-sm backdrop-blur">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center space-x-2">
            <Compass className="w-5 h-5 text-sky-400" />
            <h2 className="text-sm font-bold text-white uppercase tracking-wider">
              Network Scope & Sector Filter
            </h2>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            {/* Zone Selector */}
            <div className="flex items-center space-x-1.5">
              <label className="text-xs text-slate-400">Railway Zone:</label>
              <select
                value={selectedZone || ''}
                onChange={(e) => {
                  const val = e.target.value ? Number(e.target.value) : undefined;
                  setSelectedZone(val);
                  setSelectedDivision(undefined);
                  setSelectedCorridor(undefined);
                }}
                className="bg-slate-900 border border-slate-700 text-xs rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-sky-500"
              >
                <option value="">All Zones (WR & CR)</option>
                {zones.map((z) => (
                  <option key={z.id} value={z.id}>{z.code} – {z.name}</option>
                ))}
              </select>
            </div>

            {/* Division Selector */}
            <div className="flex items-center space-x-1.5">
              <label className="text-xs text-slate-400">Division:</label>
              <select
                value={selectedDivision || ''}
                onChange={(e) => setSelectedDivision(e.target.value ? Number(e.target.value) : undefined)}
                className="bg-slate-900 border border-slate-700 text-xs rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-sky-500"
              >
                <option value="">All Divisions</option>
                {filteredDivisions.map((d) => (
                  <option key={d.id} value={d.id}>{d.name} ({d.code})</option>
                ))}
              </select>
            </div>

            {/* Corridor Selector */}
            <div className="flex items-center space-x-1.5">
              <label className="text-xs text-slate-400">Corridor:</label>
              <select
                value={selectedCorridor || ''}
                onChange={(e) => setSelectedCorridor(e.target.value ? Number(e.target.value) : undefined)}
                className="bg-slate-900 border border-slate-700 text-xs rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-sky-500"
              >
                <option value="">All Corridors</option>
                {filteredCorridors.map((c) => (
                  <option key={c.id} value={c.id}>{c.name}</option>
                ))}
              </select>
            </div>

            <button
              onClick={() => {
                setSelectedZone(undefined);
                setSelectedDivision(undefined);
                setSelectedCorridor(undefined);
              }}
              className="text-xs text-slate-400 hover:text-white px-2 py-1.5 rounded bg-slate-700/50 hover:bg-slate-700"
            >
              Reset Filters
            </button>

            <button
              onClick={fetchStats}
              title="Refresh Data"
              className="p-1.5 rounded-lg bg-sky-950 text-sky-400 hover:bg-sky-900 border border-sky-800"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            </button>
          </div>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {/* Total Trains */}
        <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-4 shadow-sm hover:border-slate-600 transition-colors">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400">Total Registered Trains</span>
            <Train className="w-5 h-5 text-sky-400" />
          </div>
          <div className="mt-2 flex items-baseline justify-between">
            <span className="text-2xl font-black text-white">{stats?.total_trains_registered ?? '--'}</span>
            <span className="text-[10px] text-sky-400 bg-sky-950/80 px-2 py-0.5 rounded border border-sky-800">Master DB</span>
          </div>
          <p className="text-[11px] text-slate-400 mt-1">Multi-direction & route variants</p>
        </div>

        {/* Stations */}
        <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-4 shadow-sm hover:border-slate-600 transition-colors">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400">Railway Stations</span>
            <Warehouse className="w-5 h-5 text-indigo-400" />
          </div>
          <div className="mt-2 flex items-baseline justify-between">
            <span className="text-2xl font-black text-white">{stats?.total_railway_stations ?? '--'}</span>
            <span className="text-[10px] text-indigo-400 bg-indigo-950/80 px-2 py-0.5 rounded border border-indigo-800">Geo Verified</span>
          </div>
          <p className="text-[11px] text-slate-400 mt-1">Major terminals & intermediate halts</p>
        </div>

        {/* Railway Corridors */}
        <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-4 shadow-sm hover:border-slate-600 transition-colors">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400">Railway Corridors</span>
            <Layers className="w-5 h-5 text-amber-400" />
          </div>
          <div className="mt-2 flex items-baseline justify-between">
            <span className="text-2xl font-black text-white">{stats?.total_railway_corridors ?? '--'}</span>
            <span className="text-[10px] text-amber-400 bg-amber-950/80 px-2 py-0.5 rounded border border-amber-800">Active Lines</span>
          </div>
          <p className="text-[11px] text-slate-400 mt-1">MMCT–ADI, CSMT–PUNE, BSL–NK...</p>
        </div>

        {/* Daily Train Movements */}
        <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-4 shadow-sm hover:border-slate-600 transition-colors">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400">Daily Train Movements</span>
            <Activity className="w-5 h-5 text-emerald-400" />
          </div>
          <div className="mt-2 flex items-baseline justify-between">
            <span className="text-2xl font-black text-white">{stats?.daily_train_movements ?? '--'}</span>
            <span className="text-[10px] text-emerald-400 bg-emerald-950/80 px-2 py-0.5 rounded border border-emerald-800">Section Runs</span>
          </div>
          <p className="text-[11px] text-slate-400 mt-1">Operating schedules 24h cycle</p>
        </div>

        {/* Crossing Events */}
        <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-4 shadow-sm hover:border-slate-600 transition-colors">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400">Crossing Events Detected</span>
            <GitMerge className="w-5 h-5 text-cyan-400" />
          </div>
          <div className="mt-2 flex items-baseline justify-between">
            <span className="text-2xl font-black text-cyan-400">{stats?.crossing_events_count ?? '--'}</span>
            <span className="text-[10px] text-cyan-300 bg-cyan-950/80 px-2 py-0.5 rounded border border-cyan-800">Opposite UP/DOWN</span>
          </div>
          <p className="text-[11px] text-slate-400 mt-1">Station halts & section crossings</p>
        </div>

        {/* Overtaking Events */}
        <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-4 shadow-sm hover:border-slate-600 transition-colors">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400">Overtaking Events</span>
            <GitBranch className="w-5 h-5 text-purple-400" />
          </div>
          <div className="mt-2 flex items-baseline justify-between">
            <span className="text-2xl font-black text-purple-400">{stats?.overtaking_events_count ?? '--'}</span>
            <span className="text-[10px] text-purple-300 bg-purple-950/80 px-2 py-0.5 rounded border border-purple-800">Precedences</span>
          </div>
          <p className="text-[11px] text-slate-400 mt-1">Loop line & multi-track overtakes</p>
        </div>

        {/* Overtaken Train Events */}
        <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-4 shadow-sm hover:border-slate-600 transition-colors">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400">Overtaken Trains</span>
            <Activity className="w-5 h-5 text-rose-400" />
          </div>
          <div className="mt-2 flex items-baseline justify-between">
            <span className="text-2xl font-black text-rose-400">{stats?.overtaken_train_events_count ?? '--'}</span>
            <span className="text-[10px] text-rose-300 bg-rose-950/80 px-2 py-0.5 rounded border border-rose-800">Regulated</span>
          </div>
          <p className="text-[11px] text-slate-400 mt-1">Slower express & freight looped</p>
        </div>

        {/* Yard Traffic Records */}
        <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-4 shadow-sm hover:border-slate-600 transition-colors">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400">Station Yard Records</span>
            <Warehouse className="w-5 h-5 text-yellow-400" />
          </div>
          <div className="mt-2 flex items-baseline justify-between">
            <span className="text-2xl font-black text-yellow-400">{stats?.station_yard_traffic_records ?? '--'}</span>
            <span className="text-[10px] text-yellow-300 bg-yellow-950/80 px-2 py-0.5 rounded border border-yellow-800">Platform/Shunt</span>
          </div>
          <p className="text-[11px] text-slate-400 mt-1">Loop, siding & shunting movements</p>
        </div>
      </div>

      {/* Quick Launch Shortcuts to Master Modules */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        <button
          onClick={() => onNavigateTab('search')}
          className="bg-gradient-to-br from-slate-900 to-sky-950/70 p-4 rounded-xl border border-sky-800/60 hover:border-sky-500 text-left transition-all shadow-md group"
        >
          <div className="flex items-center justify-between">
            <span className="text-[10px] font-bold text-sky-400 uppercase tracking-wider">Module 1 & 7</span>
            <ArrowRight className="w-4 h-4 text-sky-400 group-hover:translate-x-1 transition-transform" />
          </div>
          <h4 className="text-sm font-bold text-white mt-1">Trains Between Stations</h4>
          <p className="text-[11px] text-slate-400 mt-1">
            44 services on Boisar–Dahanu, Train 22954 UP, 12h timings & intermediate halts.
          </p>
        </button>

        <button
          onClick={() => onNavigateTab('stations')}
          className="bg-gradient-to-br from-slate-900 to-indigo-950/70 p-4 rounded-xl border border-indigo-800/60 hover:border-indigo-500 text-left transition-all shadow-md group"
        >
          <div className="flex items-center justify-between">
            <span className="text-[10px] font-bold text-indigo-400 uppercase tracking-wider">Module 3 & 4</span>
            <ArrowRight className="w-4 h-4 text-indigo-400 group-hover:translate-x-1 transition-transform" />
          </div>
          <h4 className="text-sm font-bold text-white mt-1">Station Platform Inspector</h4>
          <p className="text-[11px] text-slate-400 mt-1">
            311 platforms, 4-level distinction (Physical, Scheduled, Announced, Confirmed).
          </p>
        </button>

        <button
          onClick={() => onNavigateTab('zones')}
          className="bg-gradient-to-br from-slate-900 to-amber-950/70 p-4 rounded-xl border border-amber-800/60 hover:border-amber-500 text-left transition-all shadow-md group"
        >
          <div className="flex items-center justify-between">
            <span className="text-[10px] font-bold text-amber-400 uppercase tracking-wider">Module 9</span>
            <ArrowRight className="w-4 h-4 text-amber-400 group-hover:translate-x-1 transition-transform" />
          </div>
          <h4 className="text-sm font-bold text-white mt-1">18 Zones & 71 Divisions</h4>
          <p className="text-[11px] text-slate-400 mt-1">
            Complete administrative directory with headquarters, route kms & electrification.
          </p>
        </button>

        <button
          onClick={() => onNavigateTab('map')}
          className="bg-gradient-to-br from-slate-900 to-emerald-950/70 p-4 rounded-xl border border-emerald-800/60 hover:border-emerald-500 text-left transition-all shadow-md group"
        >
          <div className="flex items-center justify-between">
            <span className="text-[10px] font-bold text-emerald-400 uppercase tracking-wider">Module 5 & 8</span>
            <ArrowRight className="w-4 h-4 text-emerald-400 group-hover:translate-x-1 transition-transform" />
          </div>
          <h4 className="text-sm font-bold text-white mt-1">17-Layer Network Map</h4>
          <p className="text-[11px] text-slate-400 mt-1">
            Leaflet GIS map with 17 toggles, track chainage & kinematic train scrubber.
          </p>
        </button>
      </div>

      {/* Verification Status Overview Banner */}
      <div className="bg-slate-800/60 border border-slate-700/80 rounded-xl p-4">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center space-x-3">
            <div className="p-2 rounded-lg bg-emerald-950 border border-emerald-800">
              <ShieldCheck className="w-5 h-5 text-emerald-400" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white">Event Verification & Simulation Integrity</h3>
              <p className="text-xs text-slate-400">
                Events classified by data confidence: FOIS/COA Actual Logs, Timetable Predictions, and Mathematical Section Trajectories
              </p>
            </div>
          </div>

          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2 bg-emerald-950/70 border border-emerald-800/60 px-3 py-1.5 rounded-lg">
              <CheckCircle className="w-4 h-4 text-emerald-400" />
              <div>
                <div className="text-[10px] text-emerald-300 font-semibold uppercase">Verified Actual</div>
                <div className="text-base font-bold text-white leading-none">
                  {stats?.data_verification_summary['Verified'] || 0}
                </div>
              </div>
            </div>

            <div className="flex items-center space-x-2 bg-sky-950/70 border border-sky-800/60 px-3 py-1.5 rounded-lg">
              <AlertTriangle className="w-4 h-4 text-sky-400" />
              <div>
                <div className="text-[10px] text-sky-300 font-semibold uppercase">Predicted (WTT)</div>
                <div className="text-base font-bold text-white leading-none">
                  {stats?.data_verification_summary['Predicted'] || 0}
                </div>
              </div>
            </div>

            <div className="flex items-center space-x-2 bg-purple-950/70 border border-purple-800/60 px-3 py-1.5 rounded-lg">
              <Activity className="w-4 h-4 text-purple-400" />
              <div>
                <div className="text-[10px] text-purple-300 font-semibold uppercase">Simulated Kinematic</div>
                <div className="text-base font-bold text-white leading-none">
                  {stats?.data_verification_summary['Simulated'] || 0}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Middle Row: Corridors Summary & Category Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Corridors Table (2 cols) */}
        <div className="lg:col-span-2 bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center space-x-2">
              <Layers className="w-5 h-5 text-sky-400" />
              <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                Key Railway Corridors
              </h3>
            </div>
            <button
              onClick={() => onNavigateTab('corridors')}
              className="text-xs text-sky-400 hover:text-sky-300 flex items-center space-x-1"
            >
              <span>Manage All Corridors</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-900/80 text-slate-400 uppercase text-[10px] font-semibold border-b border-slate-700">
                <tr>
                  <th className="py-2.5 px-3">Corridor Name</th>
                  <th className="py-2.5 px-3">Distance</th>
                  <th className="py-2.5 px-3">Stations</th>
                  <th className="py-2.5 px-3">Crossings</th>
                  <th className="py-2.5 px-3">Overtakes</th>
                  <th className="py-2.5 px-3">MPS</th>
                  <th className="py-2.5 px-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700/60 text-slate-300">
                {stats?.corridor_traffic_summary.map((c) => (
                  <tr key={c.id} className="hover:bg-slate-700/30 transition-colors">
                    <td className="py-2.5 px-3 font-medium text-white flex items-center space-x-2">
                      <span className="w-2 h-2 rounded-full bg-sky-400"></span>
                      <span>{c.name}</span>
                    </td>
                    <td className="py-2.5 px-3">{c.distance_km} km</td>
                    <td className="py-2.5 px-3 font-semibold text-slate-200">{c.station_count}</td>
                    <td className="py-2.5 px-3 text-cyan-400 font-bold">{c.crossings}</td>
                    <td className="py-2.5 px-3 text-purple-400 font-bold">{c.overtakes}</td>
                    <td className="py-2.5 px-3 text-amber-400">{c.max_speed} km/h</td>
                    <td className="py-2.5 px-3 text-right space-x-2">
                      <button
                        onClick={() => onNavigateTab('timeline', c.id)}
                        className="px-2 py-1 rounded bg-sky-950 text-sky-300 border border-sky-800 hover:bg-sky-900 text-[11px]"
                      >
                        Timeline
                      </button>
                      <button
                        onClick={() => onNavigateTab('crossing', c.id)}
                        className="px-2 py-1 rounded bg-slate-700 hover:bg-slate-600 text-white text-[11px]"
                      >
                        Analyze
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Train Category Distribution Pie Chart (1 col) */}
        <div className="bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm flex flex-col justify-between">
          <div>
            <div className="flex items-center space-x-2 mb-2">
              <Train className="w-5 h-5 text-indigo-400" />
              <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                Train Categories
              </h3>
            </div>
            <p className="text-xs text-slate-400 mb-4">
              Distribution of operational rakes by service priority
            </p>

            <div className="h-56 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="50%"
                    innerRadius={45}
                    outerRadius={75}
                    paddingAngle={3}
                    dataKey="value"
                  >
                    {pieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                    itemStyle={{ color: '#f8fafc', fontSize: '12px' }}
                  />
                  <Legend
                    wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }}
                    iconType="circle"
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="pt-4 border-t border-slate-700/60 flex items-center justify-between text-xs text-slate-400">
            <span>High Speed Priority:</span>
            <span className="text-white font-semibold">Vande Bharat & Rajdhani</span>
          </div>
        </div>
      </div>
    </div>
  );
};
