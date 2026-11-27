import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { RailwayZoneDetailed, RailwayDivisionDetailed } from '../../types';
import {
  Layers, MapPin, Search, ChevronRight, CheckCircle2,
  Building, Zap, Activity, Info
} from 'lucide-react';

export const ZonesAndDivisionsView: React.FC = () => {
  const [zones, setZones] = useState<RailwayZoneDetailed[]>([]);
  const [selectedZone, setSelectedZone] = useState<RailwayZoneDetailed | null>(null);
  const [divisions, setDivisions] = useState<RailwayDivisionDetailed[]>([]);
  const [searchTerm, setSearchTerm] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);

  const fetchZones = async () => {
    setLoading(true);
    try {
      const zList = await api.getZones();
      setZones(zList);
      if (zList.length > 0) {
        setSelectedZone(zList[0]);
        const dList = await api.getDivisions(zList[0].code);
        setDivisions(dList);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectZone = async (zone: RailwayZoneDetailed) => {
    setSelectedZone(zone);
    try {
      const dList = await api.getDivisions(zone.code);
      setDivisions(dList);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchZones();
  }, []);

  const filteredZones = zones.filter(z =>
    z.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    z.code.toLowerCase().includes(searchTerm.toLowerCase()) ||
    z.headquarters.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-slate-900 via-slate-800 to-amber-950 border border-amber-800/40 rounded-2xl p-6 shadow-xl">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <span className="p-2 rounded-xl bg-amber-500/10 text-amber-400 border border-amber-500/20">
                <Layers className="w-5 h-5" />
              </span>
              <h1 className="text-xl font-black text-white tracking-wide">
                All 18 Railway Zones & 71 Divisions Directory
              </h1>
            </div>
            <p className="text-xs text-slate-300 mt-1 max-w-2xl">
              Complete administrative and operational hierarchy of Indian Railways. Explore all 18 official zones, their zonal headquarters, Hindi names, electrified route kilometrage, and 71 constituent operating divisions.
            </p>
          </div>

          <div className="flex items-center space-x-3 text-xs">
            <span className="bg-amber-950 text-amber-300 px-3 py-1.5 rounded-lg border border-amber-800 font-mono font-bold">
              18 Zonal Railways
            </span>
            <span className="bg-sky-950 text-sky-300 px-3 py-1.5 rounded-lg border border-sky-800 font-mono font-bold">
              71 Operating Divisions
            </span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: 18 Zones List */}
        <div className="lg:col-span-5 space-y-3">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 shadow-sm">
            <div className="relative mb-3">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
              <input
                type="text"
                placeholder="Search zone by code, name, or headquarters..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full bg-slate-800 text-white pl-9 pr-3 py-2 rounded-lg border border-slate-700 text-xs focus:border-amber-500 focus:ring-1 focus:ring-amber-500"
              />
            </div>

            <div className="max-h-[580px] overflow-y-auto space-y-1.5 pr-1 scrollbar-thin">
              {filteredZones.map((z) => {
                const isSelected = selectedZone?.code === z.code;
                return (
                  <button
                    key={z.code}
                    onClick={() => handleSelectZone(z)}
                    className={`w-full text-left p-3 rounded-lg border transition-all flex items-center justify-between ${
                      isSelected
                        ? 'bg-amber-950/70 border-amber-500 text-white shadow-sm'
                        : 'bg-slate-800/60 border-slate-800 hover:bg-slate-800 text-slate-300'
                    }`}
                  >
                    <div>
                      <div className="flex items-center space-x-2">
                        <span className="font-mono font-black text-amber-400 text-xs bg-slate-900 px-2 py-0.5 rounded border border-slate-700">
                          {z.code}
                        </span>
                        <span className="font-bold text-xs text-white">{z.name}</span>
                      </div>
                      <div className="text-[10px] text-slate-400 mt-1">
                        HQ: <strong className="text-slate-300">{z.headquarters}</strong>
                      </div>
                    </div>
                    <div className="text-right">
                      <span className="text-[11px] font-mono font-bold text-sky-400">
                        {z.divisions_count} Divs
                      </span>
                      <span className="block text-[9px] text-slate-400 font-mono">
                        {z.route_km} km
                      </span>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>
        </div>

        {/* Right Column: Zone Details & Constituent Divisions */}
        <div className="lg:col-span-7 space-y-4">
          {selectedZone && (
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-sm space-y-5">
              {/* Header Info */}
              <div className="flex flex-wrap items-center justify-between gap-4 pb-4 border-b border-slate-800">
                <div>
                  <div className="flex items-center space-x-2">
                    <span className="font-mono font-black text-sm text-amber-400 bg-amber-950 px-2.5 py-1 rounded border border-amber-800">
                      {selectedZone.code}
                    </span>
                    <h2 className="text-lg font-black text-white">{selectedZone.name}</h2>
                  </div>
                  {selectedZone.hindi_name && (
                    <p className="text-xs text-amber-200/80 mt-0.5 font-medium">
                      {selectedZone.hindi_name}
                    </p>
                  )}
                  <p className="text-xs text-slate-400 mt-1 flex items-center space-x-2">
                    <MapPin className="w-3.5 h-3.5 text-slate-400" />
                    <span>Zonal Headquarters: <strong className="text-white">{selectedZone.headquarters}</strong></span>
                  </p>
                </div>
              </div>

              {/* Stats Grid */}
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
                <div className="bg-slate-800/80 p-3 rounded-lg border border-slate-700">
                  <span className="text-[10px] text-slate-400 font-semibold uppercase block">Route Kilometres</span>
                  <span className="text-base font-black text-white font-mono">{selectedZone.route_km} km</span>
                </div>
                <div className="bg-slate-800/80 p-3 rounded-lg border border-slate-700">
                  <span className="text-[10px] text-slate-400 font-semibold uppercase block">Electrification</span>
                  <span className="text-base font-black text-emerald-400 font-mono">{selectedZone.electrification_percentage}%</span>
                </div>
                <div className="bg-slate-800/80 p-3 rounded-lg border border-slate-700">
                  <span className="text-[10px] text-slate-400 font-semibold uppercase block">Divisions</span>
                  <span className="text-base font-black text-sky-400 font-mono">{selectedZone.divisions_count} Operating</span>
                </div>
              </div>

              {/* Divisions List */}
              <div className="space-y-2">
                <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center space-x-1.5">
                  <Building className="w-3.5 h-3.5 text-amber-400" />
                  <span>Constituent Operating Divisions ({divisions.length})</span>
                </h3>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  {divisions.map((div) => (
                    <div
                      key={div.code}
                      className="bg-slate-800/60 p-3 rounded-lg border border-slate-700/80 flex items-center justify-between"
                    >
                      <div>
                        <div className="flex items-center space-x-1.5">
                          <span className="font-mono font-bold text-amber-400 text-xs">
                            {div.code}
                          </span>
                          <span className="font-semibold text-xs text-white">
                            {div.name}
                          </span>
                        </div>
                        <span className="text-[10px] text-slate-400 block mt-0.5">
                          DRM HQ: {div.headquarters || 'Divisional Office'}
                        </span>
                      </div>
                      {div.stations_count && (
                        <span className="text-[10px] font-mono bg-slate-900 text-slate-300 px-2 py-0.5 rounded border border-slate-700">
                          {div.stations_count} Stns
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
