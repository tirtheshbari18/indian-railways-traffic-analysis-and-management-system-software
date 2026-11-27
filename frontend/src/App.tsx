import React, { useState } from 'react';
import { Navbar } from './components/Navbar';
import { DashboardView } from './components/Dashboard/DashboardView';
import { CorridorManagement } from './components/Corridors/CorridorManagement';
import { TrainDatabase } from './components/Trains/TrainDatabase';
import { CrossingAnalysisView } from './components/CrossingAnalysis/CrossingAnalysisView';
import { OvertakingAnalysisView } from './components/OvertakingAnalysis/OvertakingAnalysisView';
import { YardTrafficView } from './components/YardTraffic/YardTrafficView';
import { IntermediateAnalysisView } from './components/IntermediateAnalysis/IntermediateAnalysisView';
import { TrafficTimelineView } from './components/TrafficTimeline/TrafficTimelineView';
import { NetworkMapView } from './components/NetworkMap/NetworkMapView';
import { AdvancedAnalysisView } from './components/AdvancedAnalysis/AdvancedAnalysisView';
import { DataImportsView } from './components/DataImports/DataImportsView';
import { TrainsBetweenStationsView } from './components/TrainsBetweenStations/TrainsBetweenStationsView';
import { StationsAndPlatformsView } from './components/Stations/StationsAndPlatformsView';
import { ZonesAndDivisionsView } from './components/ZonesAndDivisions/ZonesAndDivisionsView';
import { RailwayDistancesView } from './components/Distances/RailwayDistancesView';
import { LiveTrainStatusView } from './components/LiveRunning/LiveTrainStatusView';
import { AdminDataRegistryView } from './components/Admin/AdminDataRegistryView';

export function App() {
  const [activeTab, setActiveTab] = useState<string>('dashboard');
  const [targetCorridorId, setTargetCorridorId] = useState<number | undefined>(undefined);

  const handleNavigateTab = (tab: string, corridorId?: number) => {
    if (corridorId) setTargetCorridorId(corridorId);
    setActiveTab(tab);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <Navbar activeTab={activeTab} setActiveTab={setActiveTab} />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 py-6">
        {activeTab === 'dashboard' && <DashboardView onNavigateTab={handleNavigateTab} />}
        {activeTab === 'search' && <TrainsBetweenStationsView />}
        {activeTab === 'trains' && <TrainDatabase />}
        {activeTab === 'stations' && <StationsAndPlatformsView />}
        {activeTab === 'zones' && <ZonesAndDivisionsView />}
        {activeTab === 'distances' && <RailwayDistancesView />}
        {activeTab === 'live' && <LiveTrainStatusView />}
        {activeTab === 'map' && <NetworkMapView initialCorridorId={targetCorridorId} />}
        {activeTab === 'corridors' && <CorridorManagement />}
        {activeTab === 'crossing' && <CrossingAnalysisView initialCorridorId={targetCorridorId} />}
        {activeTab === 'overtaking' && <OvertakingAnalysisView initialCorridorId={targetCorridorId} />}
        {activeTab === 'yard' && <YardTrafficView />}
        {activeTab === 'intermediate' && <IntermediateAnalysisView />}
        {activeTab === 'timeline' && <TrafficTimelineView initialCorridorId={targetCorridorId} />}
        {activeTab === 'analytics' && <AdvancedAnalysisView />}
        {activeTab === 'admin' && <AdminDataRegistryView />}
        {activeTab === 'imports' && <DataImportsView />}
      </main>

      {/* Footer */}
      <footer className="bg-slate-900 border-t border-slate-800 py-4 px-4 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-2">
          <span>
            Indian Railways Traffic Analysis & Simulation Platform &copy; 2026
          </span>
          <span className="text-[11px] text-slate-400">
            Decision-Support Only — Designed for Golden Corridors (MMCT-ADI, CSMT-PUNE, BSL-NK, NK-CSMT)
          </span>
          <span className="text-sky-400 font-mono text-[11px]">
            FastAPI + PostgreSQL + React TypeScript + Leaflet
          </span>
        </div>
      </footer>
    </div>
  );
}

export default App;
