import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { TrainLiveStatusResponse } from '../../types';
import {
  Train, Search, Radio, Clock, AlertTriangle,
  CheckCircle2, ArrowRight, Gauge, MapPin, RefreshCw
} from 'lucide-react';

export const LiveTrainStatusView: React.FC = () => {
  const [trainNumber, setTrainNumber] = useState<string>('22954');
  const [liveData, setLiveData] = useState<TrainLiveStatusResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(false);

  const fetchLiveStatus = async (tNum = trainNumber) => {
    setLoading(true);
    try {
      const data = await api.getLiveTrainStatus(tNum);
      setLiveData(data);
      setTrainNumber(tNum);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLiveStatus('22954');
  }, []);

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-slate-900 via-slate-800 to-rose-950 border border-rose-800/40 rounded-2xl p-6 shadow-xl">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <span className="p-2 rounded-xl bg-rose-500/10 text-rose-400 border border-rose-500/20">
                <Radio className="w-5 h-5 animate-pulse" />
              </span>
              <h1 className="text-xl font-black text-white tracking-wide">
                Live Train Running Status (NTES Telemetry)
              </h1>
            </div>
            <p className="text-xs text-slate-300 mt-1 max-w-2xl">
              Real-time National Train Enquiry System (NTES) spotter feed & timetable kinematic status. Track exact delays in minutes, confirmed platform arrivals, and route progress.
            </p>
          </div>

          <div className="flex items-center space-x-2 text-xs">
            <button
              onClick={() => fetchLiveStatus('22954')}
              className={`px-3 py-1.5 rounded-lg font-bold border transition-all ${
                trainNumber === '22954'
                  ? 'bg-rose-600 text-white border-rose-400 shadow-md'
                  : 'bg-slate-800 text-slate-300 hover:bg-slate-700 border-slate-600'
              }`}
            >
              22954 Gujarat SF Express (UP)
            </button>
            <button
              onClick={() => fetchLiveStatus('12951')}
              className={`px-3 py-1.5 rounded-lg font-bold border transition-all ${
                trainNumber === '12951'
                  ? 'bg-rose-600 text-white border-rose-400 shadow-md'
                  : 'bg-slate-800 text-slate-300 hover:bg-slate-700 border-slate-600'
              }`}
            >
              12951 Mumbai Rajdhani
            </button>
          </div>
        </div>
      </div>

      {/* Train Lookup Input */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 shadow-sm">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            fetchLiveStatus();
          }}
          className="flex flex-wrap items-center gap-3"
        >
          <div className="flex-1 min-w-[220px]">
            <input
              type="text"
              placeholder="Enter 5-digit Train Number (e.g. 22954, 12951, 20901)..."
              value={trainNumber}
              onChange={(e) => setTrainNumber(e.target.value.trim())}
              className="w-full bg-slate-800 text-white px-4 py-2.5 rounded-lg border border-slate-700 font-mono text-sm font-bold focus:border-rose-500 focus:ring-1 focus:ring-rose-500"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="bg-rose-600 hover:bg-rose-500 text-white font-bold py-2.5 px-5 rounded-lg text-xs transition-colors flex items-center space-x-2"
          >
            <Search className="w-4 h-4" />
            <span>{loading ? 'Connecting NTES...' : 'Track Live Train'}</span>
          </button>
        </form>
      </div>

      {/* Live Train Status Card */}
      {liveData && (
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-sm space-y-6">
          {/* Header Status Bar */}
          <div className="flex flex-wrap items-center justify-between gap-4 pb-4 border-b border-slate-800">
            <div>
              <div className="flex items-center space-x-2.5">
                <span className="font-mono font-black text-sm text-rose-300 bg-rose-950 px-2.5 py-1 rounded border border-rose-800">
                  {liveData.train_number}
                </span>
                <h2 className="text-lg font-black text-white">{liveData.train_name}</h2>
                <span className="text-xs px-2.5 py-0.5 rounded-full bg-slate-800 text-slate-300 border border-slate-700">
                  {liveData.category}
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1">
                Route: <strong className="text-white">{liveData.scheduled_origin}</strong> ➔ <strong className="text-white">{liveData.scheduled_destination}</strong>
              </p>
            </div>

            <div className="flex items-center space-x-3">
              <div className={`px-4 py-2 rounded-xl border flex items-center space-x-2 ${
                liveData.delay_minutes === 0
                  ? 'bg-emerald-950 text-emerald-300 border-emerald-800'
                  : 'bg-amber-950 text-amber-300 border-amber-800'
              }`}>
                {liveData.delay_minutes === 0 ? (
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                ) : (
                  <AlertTriangle className="w-4 h-4 text-amber-400" />
                )}
                <div>
                  <span className="block text-[10px] uppercase font-bold">NTES Running Status</span>
                  <span className="text-sm font-black font-mono">
                    {liveData.delay_minutes === 0 ? 'Right Time (On Schedule)' : `Running Late by ${liveData.delay_minutes} min`}
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Realtime Telemetry Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
            <div className="bg-slate-800/80 p-3 rounded-lg border border-slate-700">
              <span className="text-[10px] text-slate-400 uppercase font-semibold block">Current Station</span>
              <span className="text-sm font-bold text-white font-sans">{liveData.current_station}</span>
            </div>
            <div className="bg-slate-800/80 p-3 rounded-lg border border-slate-700">
              <span className="text-[10px] text-slate-400 uppercase font-semibold block">Next Station</span>
              <span className="text-sm font-bold text-sky-400 font-sans">{liveData.next_station}</span>
            </div>
            <div className="bg-slate-800/80 p-3 rounded-lg border border-slate-700">
              <span className="text-[10px] text-slate-400 uppercase font-semibold block">Confirmed Platform</span>
              <span className="text-sm font-black text-amber-300 font-mono">PF-{liveData.confirmed_platform}</span>
            </div>
            <div className="bg-slate-800/80 p-3 rounded-lg border border-slate-700">
              <span className="text-[10px] text-slate-400 uppercase font-semibold block">Track Speed</span>
              <span className="text-sm font-black text-emerald-400 font-mono">{liveData.speed_kmh} km/h</span>
            </div>
          </div>

          {/* Visual Progress Bar */}
          <div className="space-y-1.5">
            <div className="flex justify-between text-xs text-slate-400 font-mono">
              <span>Journey Completion Progress</span>
              <span className="text-white font-bold">{liveData.progress_percentage}%</span>
            </div>
            <div className="w-full bg-slate-800 rounded-full h-2.5 overflow-hidden">
              <div
                className="bg-gradient-to-r from-sky-500 via-rose-500 to-emerald-500 h-2.5 rounded-full transition-all duration-500"
                style={{ width: `${liveData.progress_percentage}%` }}
              />
            </div>
          </div>

          {/* Live Station Stops Stepper */}
          <div className="space-y-3">
            <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
              Live Station Timeline & Actual Departure Telemetry
            </h3>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs border border-slate-800 rounded-lg overflow-hidden">
                <thead className="bg-slate-800 text-slate-300 font-mono uppercase text-[10px]">
                  <tr>
                    <th className="py-2.5 px-3">Station</th>
                    <th className="py-2.5 px-3">Code</th>
                    <th className="py-2.5 px-3">Sched Dep</th>
                    <th className="py-2.5 px-3">Actual Dep</th>
                    <th className="py-2.5 px-3">Delay</th>
                    <th className="py-2.5 px-3">PF</th>
                    <th className="py-2.5 px-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800 font-mono text-slate-300">
                  {liveData.stops.map((stop, sIdx) => {
                    const isCurrent = stop.status === 'At Station' || stop.status === 'Approaching';
                    return (
                      <tr
                        key={sIdx}
                        className={`hover:bg-slate-800/40 ${
                          isCurrent ? 'bg-rose-950/20 text-white font-semibold' : ''
                        }`}
                      >
                        <td className="py-2.5 px-3 font-sans font-bold text-white">{stop.station_name}</td>
                        <td className="py-2.5 px-3 text-sky-400">{stop.station_code}</td>
                        <td className="py-2.5 px-3">{stop.scheduled_dep}</td>
                        <td className="py-2.5 px-3 text-white">{stop.actual_dep}</td>
                        <td className="py-2.5 px-3">
                          {stop.delay_min > 0 ? (
                            <span className="text-amber-400">+{stop.delay_min} min</span>
                          ) : (
                            <span className="text-emerald-400">RT</span>
                          )}
                        </td>
                        <td className="py-2.5 px-3 text-amber-300 font-bold">{stop.platform}</td>
                        <td className="py-2.5 px-3">
                          <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                            stop.status === 'Departed'
                              ? 'bg-slate-800 text-slate-400'
                              : stop.status === 'Approaching'
                              ? 'bg-rose-950 text-rose-300 border border-rose-800 animate-pulse'
                              : 'bg-sky-950 text-sky-300 border border-sky-800'
                          }`}>
                            {stop.status}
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
      )}
    </div>
  );
};
