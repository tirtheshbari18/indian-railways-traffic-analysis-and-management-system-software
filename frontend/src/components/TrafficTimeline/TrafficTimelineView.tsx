import React, { useState, useEffect, useRef } from 'react';
import { api } from '../../services/api';
import { Corridor } from '../../types';
import {
  Clock, GitMerge, GitBranch, Filter,
  Train, ArrowRight, Eye, RefreshCw
} from 'lucide-react';

interface TrafficTimelineViewProps {
  initialCorridorId?: number;
}

export const TrafficTimelineView: React.FC<TrafficTimelineViewProps> = ({ initialCorridorId }) => {
  const [corridors, setCorridors] = useState<Corridor[]>([]);
  const [selectedCorridorId, setSelectedCorridorId] = useState<number | undefined>(initialCorridorId);
  const [selectedCategory, setSelectedCategory] = useState<string>('');
  const [selectedTrainNo, setSelectedTrainNo] = useState<string>('');
  const [selectedEventType, setSelectedEventType] = useState<string>('all');
  const [selectedWeekday, setSelectedWeekday] = useState<number | undefined>(undefined);

  const [timelineData, setTimelineData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [hoveredEntity, setHoveredEntity] = useState<any | null>(null);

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

  const fetchTimeline = async () => {
    if (!selectedCorridorId) return;
    setLoading(true);
    try {
      const data = await api.getCorridorTimeline(selectedCorridorId, {
        train_number: selectedTrainNo || undefined,
        category: selectedCategory || undefined,
        weekday: selectedWeekday,
        event_type: selectedEventType !== 'all' ? selectedEventType : undefined
      });
      setTimelineData(data);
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
    fetchTimeline();
  }, [selectedCorridorId, selectedCategory, selectedTrainNo, selectedEventType, selectedWeekday]);

  // Diagram Dimensions
  const svgWidth = 1000;
  const svgHeight = 560;
  const margin = { top: 30, right: 30, bottom: 40, left: 100 };
  const plotWidth = svgWidth - margin.left - margin.right;
  const plotHeight = svgHeight - margin.top - margin.bottom;

  const totalDistance = timelineData?.total_distance_km || 500;

  // Scale functions: Time (0 to 1440 min) -> X (0 to plotWidth)
  const scaleX = (min: number) => margin.left + (min / 1440) * plotWidth;
  // Scale functions: Distance (0 to totalDistance) -> Y (0 to plotHeight)
  const scaleY = (dist: number) => margin.top + (dist / totalDistance) * plotHeight;

  // Hourly grid lines
  const hours = Array.from({ length: 25 }, (_, i) => i);

  return (
    <div className="space-y-6">
      {/* Control Bar */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl p-4 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <Clock className="w-5 h-5 text-sky-400" />
              <h2 className="text-base font-bold text-white uppercase tracking-wider">
                Time-Distance Stringline Diagram (Marey Chart)
              </h2>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Standard Indian Railways graphical movement timeline: Distance (Y-axis) vs Time of Day 00:00–24:00 (X-axis)
            </p>
          </div>

          <div className="flex items-center space-x-3">
            <button
              onClick={fetchTimeline}
              className="flex items-center space-x-1.5 px-3 py-1.5 bg-slate-700 hover:bg-slate-600 text-slate-200 rounded-lg text-xs font-medium"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="mt-4 pt-4 border-t border-slate-700/70 grid grid-cols-2 md:grid-cols-5 gap-3 text-xs">
          <div>
            <label className="text-slate-400 block mb-1 font-medium">Corridor:</label>
            <select
              value={selectedCorridorId || ''}
              onChange={(e) => setSelectedCorridorId(Number(e.target.value))}
              className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-lg p-1.5 focus:outline-none focus:border-sky-500"
            >
              {corridors.map((c) => (
                <option key={c.id} value={c.id}>{c.name} ({c.code})</option>
              ))}
            </select>
          </div>

          <div>
            <label className="text-slate-400 block mb-1 font-medium">Train Category:</label>
            <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-lg p-1.5 focus:outline-none focus:border-sky-500"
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

          <div>
            <label className="text-slate-400 block mb-1 font-medium">Event Highlight:</label>
            <select
              value={selectedEventType}
              onChange={(e) => setSelectedEventType(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-lg p-1.5 focus:outline-none focus:border-sky-500"
            >
              <option value="all">All Events (Crossings & Overtakes)</option>
              <option value="crossing">Crossings Only</option>
              <option value="overtaking">Overtakes Only</option>
              <option value="halt">Station Halts Only</option>
            </select>
          </div>

          <div>
            <label className="text-slate-400 block mb-1 font-medium">Filter Train No:</label>
            <input
              type="text"
              placeholder="e.g. 20901, 12009"
              value={selectedTrainNo}
              onChange={(e) => setSelectedTrainNo(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-lg p-1.5 focus:outline-none focus:border-sky-500"
            />
          </div>

          <div>
            <label className="text-slate-400 block mb-1 font-medium">Weekday:</label>
            <select
              value={selectedWeekday === undefined ? '' : selectedWeekday}
              onChange={(e) => setSelectedWeekday(e.target.value === '' ? undefined : Number(e.target.value))}
              className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-lg p-1.5 focus:outline-none focus:border-sky-500"
            >
              <option value="">All Days</option>
              <option value="0">Monday</option>
              <option value="1">Tuesday</option>
              <option value="2">Wednesday</option>
              <option value="3">Thursday</option>
              <option value="4">Friday</option>
              <option value="5">Saturday</option>
              <option value="6">Sunday</option>
            </select>
          </div>
        </div>
      </div>

      {/* Marey Diagram SVG Canvas */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 shadow-inner relative overflow-x-auto">
        <div className="flex items-center justify-between mb-2 px-2 text-xs">
          <div className="flex items-center space-x-4">
            <span className="text-slate-400 font-semibold">Traversing Trajectories:</span>
            <span className="flex items-center space-x-1">
              <span className="w-3 h-0.5 bg-indigo-500"></span>
              <span className="text-indigo-400">Vande Bharat</span>
            </span>
            <span className="flex items-center space-x-1">
              <span className="w-3 h-0.5 bg-red-500"></span>
              <span className="text-red-400">Rajdhani</span>
            </span>
            <span className="flex items-center space-x-1">
              <span className="w-3 h-0.5 bg-sky-500"></span>
              <span className="text-sky-400">Shatabdi</span>
            </span>
            <span className="flex items-center space-x-1">
              <span className="w-3 h-0.5 bg-amber-500"></span>
              <span className="text-amber-400">Mail/Express</span>
            </span>
            <span className="flex items-center space-x-1">
              <span className="w-3 h-0.5 bg-yellow-600"></span>
              <span className="text-yellow-600">Freight</span>
            </span>
          </div>

          <div className="flex items-center space-x-3 text-[11px] text-slate-400">
            <span className="flex items-center space-x-1">
              <span className="w-2.5 h-2.5 rounded-full bg-cyan-400"></span>
              <span>Crossing Point</span>
            </span>
            <span className="flex items-center space-x-1">
              <span className="w-2.5 h-2.5 rounded-full bg-purple-400"></span>
              <span>Overtake Point</span>
            </span>
          </div>
        </div>

        {/* Hover Tooltip Overlay */}
        {hoveredEntity && (
          <div className="absolute top-14 right-6 z-20 bg-slate-950/95 border border-sky-500/80 p-3 rounded-xl shadow-2xl text-xs max-w-sm pointer-events-none">
            {hoveredEntity.type === 'trajectory' && (
              <div className="space-y-1">
                <div className="flex items-center space-x-2">
                  <span className="font-mono font-bold text-sky-400">{hoveredEntity.train_number}</span>
                  <span className="font-bold text-white">{hoveredEntity.train_name}</span>
                </div>
                <div className="text-[11px] text-slate-300">
                  Category: <b className="text-white">{hoveredEntity.train_category}</b> | Direction: <b>{hoveredEntity.direction}</b>
                </div>
                <div className="text-[11px] text-amber-400">
                  Scheduled Speed: {hoveredEntity.scheduled_speed_kmh} km/h
                </div>
              </div>
            )}
            {hoveredEntity.type === 'crossing' && (
              <div className="space-y-1">
                <div className="flex items-center space-x-1.5 text-cyan-400 font-bold">
                  <GitMerge className="w-4 h-4" />
                  <span>Crossing Event ({hoveredEntity.time_str})</span>
                </div>
                <div className="text-white font-medium">{hoveredEntity.location}</div>
                <div className="text-[11px] text-slate-300">
                  Train 1 (DOWN): <b className="text-sky-300">{hoveredEntity.train1_number}</b> vs Train 2 (UP): <b className="text-indigo-300">{hoveredEntity.train2_number}</b>
                </div>
                <div className="text-[10px] text-emerald-400">{hoveredEntity.verification_status} Status</div>
              </div>
            )}
            {hoveredEntity.type === 'overtaking' && (
              <div className="space-y-1">
                <div className="flex items-center space-x-1.5 text-purple-400 font-bold">
                  <GitBranch className="w-4 h-4" />
                  <span>Overtaking Event ({hoveredEntity.time_str})</span>
                </div>
                <div className="text-white font-medium">{hoveredEntity.location}</div>
                <div className="text-[11px] text-slate-300">
                  Overtaking: <b className="text-sky-300">{hoveredEntity.overtaking_number}</b> over <b className="text-amber-300">{hoveredEntity.overtaken_number}</b>
                </div>
                <div className="text-[10px] text-amber-400">Detention: {hoveredEntity.overtaken_halt_minutes} min loop dwell</div>
              </div>
            )}
          </div>
        )}

        <svg
          viewBox={`0 0 ${svgWidth} ${svgHeight}`}
          className="w-full h-auto select-none"
          style={{ minWidth: '800px' }}
        >
          {/* Background grid */}
          <rect x={margin.left} y={margin.top} width={plotWidth} height={plotHeight} fill="#0b1329" />

          {/* Vertical Hourly Grid Lines */}
          {hours.map((hr) => {
            const x = scaleX(hr * 60);
            return (
              <g key={`hr-${hr}`}>
                <line
                  x1={x}
                  y1={margin.top}
                  x2={x}
                  y2={margin.top + plotHeight}
                  stroke={hr % 6 === 0 ? '#334155' : '#1e293b'}
                  strokeWidth={hr % 6 === 0 ? 1 : 0.5}
                />
                <text
                  x={x}
                  y={margin.top + plotHeight + 18}
                  fill="#94a3b8"
                  fontSize="9"
                  textAnchor="middle"
                  fontFamily="monospace"
                >
                  {`${hr.toString().padStart(2, '0')}:00`}
                </text>
              </g>
            );
          })}

          {/* Horizontal Station Distance Lines */}
          {timelineData?.stations?.map((st: any) => {
            const y = scaleY(st.distance_km);
            return (
              <g key={`st-${st.station_id}`}>
                <line
                  x1={margin.left}
                  y1={y}
                  x2={margin.left + plotWidth}
                  y2={y}
                  stroke="#1e293b"
                  strokeDasharray="2,2"
                />
                <text
                  x={margin.left - 8}
                  y={y + 3}
                  fill="#cbd5e1"
                  fontSize="9"
                  textAnchor="end"
                  fontWeight="bold"
                  fontFamily="monospace"
                >
                  {st.code}
                </text>
                <text
                  x={margin.left + plotWidth + 6}
                  y={y + 3}
                  fill="#64748b"
                  fontSize="8"
                  textAnchor="start"
                >
                  {st.distance_km}km
                </text>
              </g>
            );
          })}

          {/* Train Trajectories (Stringlines) */}
          {timelineData?.trajectories?.map((tr: any) => {
            // Build polyline points: for each stop, draw to arrival, then if halt > 0 horizontal to departure, then next stop
            const pathSegments: string[] = [];
            for (let i = 0; i < tr.points.length; i++) {
              const pt = tr.points[i];
              const xArr = scaleX(pt.arr_minute);
              const xDep = scaleX(pt.dep_minute);
              const y = scaleY(pt.distance_km);

              if (i === 0) {
                pathSegments.push(`M ${xDep} ${y}`);
              } else {
                pathSegments.push(`L ${xArr} ${y}`);
                if (pt.halt_minutes > 0) {
                  pathSegments.push(`L ${xDep} ${y}`);
                }
              }
            }
            const pathD = pathSegments.join(' ');

            return (
              <g key={`traj-${tr.train_id}`}>
                <path
                  d={pathD}
                  fill="none"
                  stroke={tr.color}
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  className="hover:stroke-white hover:stroke-[3.5] cursor-pointer transition-all"
                  onMouseEnter={() => setHoveredEntity({ type: 'trajectory', ...tr })}
                  onMouseLeave={() => setHoveredEntity(null)}
                />
              </g>
            );
          })}

          {/* Crossing Markers */}
          {timelineData?.crossings?.map((cr: any) => {
            const x = scaleX(cr.time_minute);
            const y = scaleY(cr.distance_km);
            return (
              <g
                key={`cross-${cr.id}`}
                className="cursor-pointer"
                onMouseEnter={() => setHoveredEntity(cr)}
                onMouseLeave={() => setHoveredEntity(null)}
              >
                <circle cx={x} cy={y} r="5" fill="#06b6d4" stroke="#ffffff" strokeWidth="1.5" />
              </g>
            );
          })}

          {/* Overtaking Markers */}
          {timelineData?.overtakings?.map((ov: any) => {
            const x = scaleX(ov.time_minute);
            const y = scaleY(ov.distance_km);
            return (
              <g
                key={`ov-${ov.id}`}
                className="cursor-pointer"
                onMouseEnter={() => setHoveredEntity(ov)}
                onMouseLeave={() => setHoveredEntity(null)}
              >
                <polygon
                  points={`${x},${y - 6} ${x + 6},${y + 4} ${x - 6},${y + 4}`}
                  fill="#c084fc"
                  stroke="#ffffff"
                  strokeWidth="1.5"
                />
              </g>
            );
          })}
        </svg>
      </div>
    </div>
  );
};
