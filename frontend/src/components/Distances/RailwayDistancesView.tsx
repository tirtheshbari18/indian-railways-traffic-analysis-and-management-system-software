import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { RailwayDistance } from '../../types';
import {
  Compass, Search, ArrowRight, CheckCircle2,
  Gauge, Layers, Zap, Info
} from 'lucide-react';

export const RailwayDistancesView: React.FC = () => {
  const [consecutiveDistances, setConsecutiveDistances] = useState<RailwayDistance[]>([]);
  const [fromCode, setFromCode] = useState<string>('BOR');
  const [toCode, setToCode] = useState<string>('DRD');
  const [calculatedDistance, setCalculatedDistance] = useState<RailwayDistance | null>(null);
  const [loading, setLoading] = useState<boolean>(false);

  const fetchConsecutive = async () => {
    try {
      const data = await api.getConsecutiveDistances('MMCT-ADI');
      setConsecutiveDistances(data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleCalculateDistance = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setLoading(true);
    try {
      const res = await api.getDistanceBetween(fromCode, toCode);
      setCalculatedDistance(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchConsecutive();
    handleCalculateDistance();
  }, []);

  let cumulativeKm = 0;

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-slate-900 via-slate-800 to-teal-950 border border-teal-800/40 rounded-2xl p-6 shadow-xl">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <span className="p-2 rounded-xl bg-teal-500/10 text-teal-400 border border-teal-500/20">
                <Compass className="w-5 h-5" />
              </span>
              <h1 className="text-xl font-black text-white tracking-wide">
                Railway Distances & Consecutive Station Chainage
              </h1>
            </div>
            <p className="text-xs text-slate-300 mt-1 max-w-2xl">
              Surveyed Indian Railways track chainage in exact rail kilometres. Calculate point-to-point rail distances between any station pair and inspect consecutive station section chainage along golden corridors.
            </p>
          </div>

          <div className="flex items-center space-x-2 text-xs">
            <span className="bg-teal-950 text-teal-300 px-3 py-1.5 rounded-lg border border-teal-800 font-mono font-bold">
              Engineering Chainage System
            </span>
          </div>
        </div>
      </div>

      {/* Point to Point Distance Calculator */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-sm">
        <h2 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-3">
          Point-to-Point Rail Distance Calculator
        </h2>
        <form onSubmit={handleCalculateDistance} className="grid grid-cols-1 md:grid-cols-12 gap-3 items-end">
          <div className="md:col-span-4">
            <label className="block text-xs font-bold text-slate-400 mb-1 uppercase">From Station Code</label>
            <input
              type="text"
              value={fromCode}
              onChange={(e) => setFromCode(e.target.value.toUpperCase())}
              placeholder="e.g. BOR or MMCT"
              className="w-full bg-slate-800 text-white px-3 py-2 rounded-lg border border-slate-700 font-mono text-xs font-bold"
            />
          </div>

          <div className="md:col-span-4">
            <label className="block text-xs font-bold text-slate-400 mb-1 uppercase">To Station Code</label>
            <input
              type="text"
              value={toCode}
              onChange={(e) => setToCode(e.target.value.toUpperCase())}
              placeholder="e.g. DRD or ADI"
              className="w-full bg-slate-800 text-white px-3 py-2 rounded-lg border border-slate-700 font-mono text-xs font-bold"
            />
          </div>

          <div className="md:col-span-4">
            <button
              type="submit"
              disabled={loading}
              className="w-full bg-teal-600 hover:bg-teal-500 text-white font-bold py-2 px-4 rounded-lg text-xs transition-colors flex items-center justify-center space-x-1.5"
            >
              <Compass className="w-4 h-4" />
              <span>{loading ? 'Querying...' : 'Calculate Rail Distance'}</span>
            </button>
          </div>
        </form>

        {calculatedDistance && (
          <div className="mt-4 p-4 rounded-lg bg-teal-950/40 border border-teal-800/60 flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center space-x-3">
              <span className="font-mono text-base font-black text-white">
                {calculatedDistance.from_station_code}
              </span>
              <ArrowRight className="w-4 h-4 text-teal-400" />
              <span className="font-mono text-base font-black text-white">
                {calculatedDistance.to_station_code}
              </span>
            </div>
            <div className="flex items-center space-x-4">
              <div className="text-right">
                <span className="text-[10px] text-slate-400 uppercase font-semibold block">Official Rail Track KM</span>
                <span className="text-xl font-black text-teal-300 font-mono">
                  {calculatedDistance.distance_km} KM
                </span>
              </div>
              <span className="px-2.5 py-1 rounded bg-teal-900/60 text-teal-300 text-xs font-semibold border border-teal-700">
                Max MPS: {calculatedDistance.speed_limit_kmh || 130} km/h
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Consecutive Station Chainage Matrix */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-sm font-bold text-white uppercase tracking-wider">
              Western Railway Golden Corridor (MMCT – DRD – ADI) Station Chainage
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">
              Sequential station-to-station rail distance and cumulative corridor chainage from Mumbai Central (0.0 km)
            </p>
          </div>
          <span className="text-xs font-mono text-teal-400 font-bold bg-teal-950 px-2.5 py-1 rounded border border-teal-800">
            {consecutiveDistances.length} Track Sections
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border border-slate-800 rounded-lg overflow-hidden">
            <thead className="bg-slate-800 text-slate-300 font-mono uppercase text-[10px]">
              <tr>
                <th className="py-2.5 px-3">#</th>
                <th className="py-2.5 px-3">From Station</th>
                <th className="py-2.5 px-3">To Station</th>
                <th className="py-2.5 px-3">Inter-Station Distance</th>
                <th className="py-2.5 px-3">Cumulative Chainage</th>
                <th className="py-2.5 px-3">Tracks Count</th>
                <th className="py-2.5 px-3">Section Speed Limit</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800 font-mono text-slate-300">
              {consecutiveDistances.map((item, idx) => {
                cumulativeKm += item.distance_km;
                const isBoisarSection = item.from_station_code === 'BOR' || item.to_station_code === 'BOR';
                return (
                  <tr
                    key={item.id}
                    className={`hover:bg-slate-800/40 ${
                      isBoisarSection ? 'bg-teal-950/20 text-white font-semibold' : ''
                    }`}
                  >
                    <td className="py-2.5 px-3 text-slate-500">{idx + 1}</td>
                    <td className="py-2.5 px-3 font-sans">
                      <span className="font-bold text-white">{item.from_station_name}</span>{' '}
                      <span className="text-teal-400">({item.from_station_code})</span>
                    </td>
                    <td className="py-2.5 px-3 font-sans">
                      <span className="font-bold text-white">{item.to_station_name}</span>{' '}
                      <span className="text-teal-400">({item.to_station_code})</span>
                    </td>
                    <td className="py-2.5 px-3 text-amber-300 font-bold">{item.distance_km.toFixed(1)} km</td>
                    <td className="py-2.5 px-3 text-sky-400 font-bold">{cumulativeKm.toFixed(1)} km</td>
                    <td className="py-2.5 px-3">{item.line_count || 2} Lines (Broad Gauge)</td>
                    <td className="py-2.5 px-3 text-emerald-400">{item.speed_limit_kmh || 130} km/h</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
