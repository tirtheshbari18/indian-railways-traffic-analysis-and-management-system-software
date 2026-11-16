import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { Corridor } from '../../types';
import {
  BarChart3, AlertOctagon, TrendingUp, Layers,
  Clock, Gauge, Download, CheckCircle2
} from 'lucide-react';
import {
  BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ResponsiveContainer, AreaChart, Area
} from 'recharts';

export const AdvancedAnalysisView: React.FC = () => {
  const [corridors, setCorridors] = useState<Corridor[]>([]);
  const [selectedCorridorId, setSelectedCorridorId] = useState<number | undefined>(undefined);

  const [congestionData, setCongestionData] = useState<any>(null);
  const [categoryData, setCategoryData] = useState<any[]>([]);
  const [stationRanking, setStationRanking] = useState<any[]>([]);
  const [weekdayData, setWeekdayData] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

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

  const fetchAdvancedAnalytics = async () => {
    if (!selectedCorridorId) return;
    setLoading(true);
    try {
      const [cong, cats, stns, days] = await Promise.all([
        api.getCorridorCongestion(selectedCorridorId),
        api.getCategoryComparison(),
        api.getStationTrafficRanking(10),
        api.getWeekdayDistribution()
      ]);
      setCongestionData(cong);
      setCategoryData(cats.categories);
      setStationRanking(stns.stations);
      setWeekdayData(days.days);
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
    fetchAdvancedAnalytics();
  }, [selectedCorridorId]);

  return (
    <div className="space-y-6">
      {/* Top Selector Bar */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl p-4 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <BarChart3 className="w-5 h-5 text-sky-400" />
              <h2 className="text-base font-bold text-white uppercase tracking-wider">
                Advanced Operations Analytics & Bottleneck Diagnostic
              </h2>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Corridor saturation curves, minimum headway stress, category running speed comparisons, and weekday capacity modeling
            </p>
          </div>

          <div className="flex items-center space-x-2 text-xs">
            <label className="text-slate-400 font-medium">Select Corridor:</label>
            <select
              value={selectedCorridorId || ''}
              onChange={(e) => setSelectedCorridorId(Number(e.target.value))}
              className="bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-sky-500"
            >
              {corridors.map((c) => (
                <option key={c.id} value={c.id}>{c.name} ({c.code})</option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Row 1: Hourly Congestion Curve & Bottleneck Section Table */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Hourly Congestion Chart (7 cols) */}
        <div className="lg:col-span-7 bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm space-y-3">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                24-Hour Corridor Congestion & Train Frequency Index
              </h3>
              <p className="text-xs text-slate-400">
                Total trains dispatched per hour vs section saturation limit
              </p>
            </div>
            <span className="text-xs font-semibold px-2 py-0.5 rounded bg-sky-950 text-sky-300 border border-sky-800">
              Peak: 07:00-11:00 & 16:00-20:00
            </span>
          </div>

          <div className="h-64 w-full pt-2">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={congestionData?.hourly_congestion || []}>
                <defs>
                  <linearGradient id="congGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#0284c7" stopOpacity={0.8}/>
                    <stop offset="95%" stopColor="#0284c7" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="hour" stroke="#94a3b8" fontSize={10} />
                <YAxis stroke="#94a3b8" fontSize={10} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  itemStyle={{ color: '#f8fafc', fontSize: '12px' }}
                />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Area type="monotone" dataKey="total_trains" name="Total Trains" stroke="#38bdf8" fillOpacity={1} fill="url(#congGradient)" />
                <Line type="monotone" dataKey="avg_speed" name="Avg Speed (km/h)" stroke="#fbbf24" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Bottleneck Sections (5 cols) */}
        <div className="lg:col-span-5 bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm space-y-3">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center space-x-1.5">
                <AlertOctagon className="w-4 h-4 text-rose-400" />
                <span>Section Bottleneck Diagnostic</span>
              </h3>
              <p className="text-xs text-slate-400">Headway stress score from crossings & overtakes</p>
            </div>
          </div>

          <div className="overflow-x-auto max-h-64 overflow-y-auto pr-1">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-900/90 text-slate-400 uppercase text-[10px] font-semibold border-b border-slate-700">
                <tr>
                  <th className="py-2 px-2">Block Section</th>
                  <th className="py-2 px-2">Span</th>
                  <th className="py-2 px-2">Events</th>
                  <th className="py-2 px-2">Stress Level</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700/60 text-slate-300">
                {congestionData?.section_stress?.map((sec: any, idx: number) => {
                  const isCrit = sec.stress_index >= 0.7;
                  const isMod = sec.stress_index >= 0.4 && sec.stress_index < 0.7;
                  return (
                    <tr key={idx} className="hover:bg-slate-700/30">
                      <td className="py-2 px-2 font-mono font-bold text-white">{sec.section}</td>
                      <td className="py-2 px-2">{sec.distance_km} km</td>
                      <td className="py-2 px-2 text-slate-300 font-semibold">{sec.crossings_count + sec.overtakings_count}</td>
                      <td className="py-2 px-2">
                        <span
                          className={`px-2 py-0.5 rounded text-[10px] font-bold border ${
                            isCrit
                              ? 'bg-rose-950 text-rose-300 border-rose-800'
                              : isMod
                              ? 'bg-amber-950 text-amber-300 border-amber-800'
                              : 'bg-emerald-950 text-emerald-300 border-emerald-800'
                          }`}
                        >
                          {sec.status} ({Math.round(sec.stress_index * 100)}%)
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Row 2: Category Speed & Halt Analytics + Station Throughput */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Category Performance Bar Chart (6 cols) */}
        <div className="lg:col-span-6 bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm space-y-3">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider">
            Train Category Speed & Commercial Performance
          </h3>
          <p className="text-xs text-slate-400">
            Average scheduled running speed vs maximum permissible speed (MPS)
          </p>

          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={categoryData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="category" stroke="#94a3b8" fontSize={9} interval={0} />
                <YAxis stroke="#94a3b8" fontSize={10} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  itemStyle={{ color: '#f8fafc', fontSize: '12px' }}
                />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Bar dataKey="avg_scheduled_speed" name="Scheduled Speed (km/h)" fill="#0284c7" radius={[4, 4, 0, 0]} />
                <Bar dataKey="avg_max_speed" name="Max Speed MPS (km/h)" fill="#10b981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Station Traffic Ranking (6 cols) */}
        <div className="lg:col-span-6 bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm space-y-3">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider">
            Station Commercial Traffic & Platform Throughput
          </h3>
          <p className="text-xs text-slate-400">
            Top railway stations ranked by scheduled train calls and average dwell time
          </p>

          <div className="overflow-x-auto border border-slate-700/80 rounded-lg">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-900/90 text-slate-400 uppercase text-[10px] font-semibold border-b border-slate-700">
                <tr>
                  <th className="py-2.5 px-3">Station</th>
                  <th className="py-2.5 px-3">Platforms</th>
                  <th className="py-2.5 px-3">Stops</th>
                  <th className="py-2.5 px-3">Through</th>
                  <th className="py-2.5 px-3">Total Calls</th>
                  <th className="py-2.5 px-3">Total Dwell</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700/60 text-slate-300">
                {stationRanking.map((st) => (
                  <tr key={st.station_id} className="hover:bg-slate-700/30">
                    <td className="py-2 px-3 font-semibold text-white">
                      <span className="font-mono text-sky-400 font-bold mr-1">{st.station_code}</span>
                      <span>{st.station_name}</span>
                    </td>
                    <td className="py-2 px-3 text-slate-300">{st.platforms} PF</td>
                    <td className="py-2 px-3 text-amber-400 font-bold">{st.stops_count}</td>
                    <td className="py-2 px-3 text-slate-400">{st.through_count}</td>
                    <td className="py-2 px-3 text-emerald-400 font-bold">{st.total_trains}</td>
                    <td className="py-2 px-3 text-slate-400">{st.total_halt_mins} min</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};
