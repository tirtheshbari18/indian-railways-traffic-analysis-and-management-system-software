import React from 'react';
import {
  Train, GitMerge, GitBranch, Warehouse,
  Clock, Map, BarChart3, Database, ShieldAlert, CheckCircle2,
  Calendar, Layers, Search, Compass, Radio, ShieldCheck, Building
} from 'lucide-react';

interface NavbarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
}

export const Navbar: React.FC<NavbarProps> = ({ activeTab, setActiveTab }) => {
  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: BarChart3 },
    { id: 'search', label: 'Trains Between Stations', icon: Search, badge: 'BOR-DRD (44)' },
    { id: 'trains', label: 'Train Master', icon: Train },
    { id: 'stations', label: 'Stations & Platforms', icon: Warehouse, badge: '311 PFs' },
    { id: 'zones', label: '18 Zones & 71 Divisions', icon: Building, badge: '18 Zones' },
    { id: 'distances', label: 'Distances & Chainage', icon: Compass },
    { id: 'live', label: 'Live NTES Tracker', icon: Radio },
    { id: 'map', label: 'Network Map', icon: Map, badge: '17 Layers' },
    { id: 'corridors', label: 'Corridors', icon: Layers },
    { id: 'crossing', label: 'Crossing Engine', icon: GitMerge },
    { id: 'overtaking', label: 'Overtaking Module', icon: GitBranch },
    { id: 'yard', label: 'Station Yard', icon: Warehouse },
    { id: 'intermediate', label: 'Intermediate Section', icon: Map },
    { id: 'timeline', label: 'Traffic Timeline', icon: Clock },
    { id: 'analytics', label: 'Analytics', icon: BarChart3 },
    { id: 'admin', label: 'Admin & Diagnostics', icon: ShieldCheck },
    { id: 'imports', label: 'Data Imports', icon: Database },
  ];

  return (
    <header className="bg-slate-900 border-b border-slate-800 sticky top-0 z-50 shadow-md">
      {/* Disclaimer and Top Bar */}
      <div className="bg-amber-950/80 border-b border-amber-900/60 px-4 py-1 text-xs text-amber-200 flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center space-x-2">
          <ShieldAlert className="w-4 h-4 text-amber-400" />
          <span className="font-semibold uppercase tracking-wide">
            Railway Decision-Support & Simulation Platform
          </span>
          <span className="text-amber-300/70 hidden sm:inline">
            | Safe advisory system. Does not issue movement authorities or control signalling / points equipment.
          </span>
        </div>
        <div className="flex items-center space-x-4 text-slate-300">
          <span className="flex items-center space-x-1">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
            <span className="text-emerald-400 font-medium">Model Operational</span>
          </span>
          <span className="flex items-center space-x-1 text-slate-400">
            <Calendar className="w-3.5 h-3.5" />
            <span>Operational Date: 16 Nov 2026</span>
          </span>
        </div>
      </div>

      {/* Main Header */}
      <div className="max-w-7xl mx-auto px-4 py-3 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-red-600 to-sky-700 flex items-center justify-center shadow-lg shadow-sky-950/50 border border-sky-400/30">
            <Train className="w-6 h-6 text-white" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <span className="font-black text-lg tracking-wider text-white">
                INDIAN RAILWAYS
              </span>
              <span className="bg-sky-900/80 text-sky-300 text-[10px] font-bold px-2 py-0.5 rounded border border-sky-700">
                CRIS DSS 2026
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Corridor Traffic Simulation, Crossing & Overtaking Analysis System
            </p>
          </div>
        </div>

        {/* Global Zone Indicators */}
        <div className="flex items-center space-x-2 text-xs">
          <span className="px-2.5 py-1 rounded bg-slate-800 text-sky-300 border border-slate-700 font-medium">
            WR (Western)
          </span>
          <span className="px-2.5 py-1 rounded bg-slate-800 text-amber-300 border border-slate-700 font-medium">
            CR (Central)
          </span>
          <span className="px-2.5 py-1 rounded bg-slate-800 text-slate-400 border border-slate-700">
            Broad Gauge 25kV AC
          </span>
        </div>
      </div>

      {/* Navigation tabs */}
      <div className="max-w-7xl mx-auto px-4 overflow-x-auto">
        <nav className="flex space-x-1 py-1 scrollbar-none">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`flex items-center space-x-2 px-3.5 py-2 text-xs font-semibold rounded-t-md transition-colors whitespace-nowrap border-b-2 ${
                  isActive
                    ? 'bg-slate-800/90 text-sky-400 border-sky-500 shadow-inner'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40 border-transparent'
                }`}
              >
                <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-sky-400' : 'text-slate-400'}`} />
                <span>{item.label}</span>
                {item.badge && (
                  <span className={`text-[9px] px-1.5 py-0.2 rounded font-mono font-bold ${
                    isActive ? 'bg-sky-500/20 text-sky-300' : 'bg-slate-800 text-slate-400'
                  }`}>
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>
      </div>
    </header>
  );
};
