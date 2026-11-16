import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import {
  Database, UploadCloud, CheckCircle2, ShieldCheck,
  FileText, AlertCircle, RefreshCw, Layers
} from 'lucide-react';

export const DataImportsView: React.FC = () => {
  const [sources, setSources] = useState<any[]>([]);
  const [importType, setImportType] = useState<string>('stations');
  const [selectedSourceId, setSelectedSourceId] = useState<number | undefined>(undefined);
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [resultMessage, setResultMessage] = useState<any | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const fetchSources = async () => {
    try {
      const data = await api.getDataSources();
      setSources(data);
      if (data.length > 0) {
        setSelectedSourceId(data[0].id);
      }
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchSources();
  }, []);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      setErrorMessage('Please select a CSV file to upload.');
      return;
    }
    setErrorMessage(null);
    setResultMessage(null);
    setUploading(true);

    try {
      const res = await api.importCsv(importType, file, selectedSourceId);
      setResultMessage(res);
      setFile(null);
    } catch (err: any) {
      setErrorMessage(err.message || 'File upload failed');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Title Bar */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl p-4 shadow-sm">
        <div className="flex items-center space-x-2">
          <Database className="w-5 h-5 text-sky-400" />
          <h2 className="text-base font-bold text-white uppercase tracking-wider">
            Verified Railway Data Sources & CSV Ingestion Engine
          </h2>
        </div>
        <p className="text-xs text-slate-400 mt-0.5">
          Authorized external feeds (FOIS, COA, NTES), working timetable masters, and bulk infrastructure CSV imports
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Upload Form (6 cols) */}
        <div className="lg:col-span-6 bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm space-y-4">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center space-x-2">
            <UploadCloud className="w-4 h-4 text-sky-400" />
            <span>Ingest Railway Dataset (CSV)</span>
          </h3>

          {errorMessage && (
            <div className="p-3 rounded-lg bg-rose-950/80 border border-rose-800 text-rose-300 text-xs flex items-center space-x-2">
              <AlertCircle className="w-4 h-4 flex-shrink-0" />
              <span>{errorMessage}</span>
            </div>
          )}

          {resultMessage && (
            <div className="p-3 rounded-lg bg-emerald-950/80 border border-emerald-800 text-emerald-300 text-xs flex items-start space-x-2">
              <CheckCircle2 className="w-4 h-4 flex-shrink-0 mt-0.5" />
              <div>
                <span className="font-bold">{resultMessage.message}</span>
                <div className="mt-1 text-[11px] text-emerald-400">
                  Imported {resultMessage.records_imported} {resultMessage.import_type} records.
                </div>
              </div>
            </div>
          )}

          <form onSubmit={handleUpload} className="space-y-4 text-xs">
            <div>
              <label className="text-slate-300 block mb-1 font-medium">Dataset Type:</label>
              <select
                value={importType}
                onChange={(e) => setImportType(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-lg p-2 focus:outline-none focus:border-sky-500"
              >
                <option value="stations">Railway Stations (Code, Name, Lat, Lng, Platforms)</option>
                <option value="trains">Train Master Records (Number, Name, Category, Speed)</option>
                <option value="yard_events">Station Yard & Track Traffic (Platform, Loop Line, Shunting)</option>
              </select>
            </div>

            <div>
              <label className="text-slate-300 block mb-1 font-medium">Attributed Data Source:</label>
              <select
                value={selectedSourceId || ''}
                onChange={(e) => setSelectedSourceId(Number(e.target.value))}
                className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-lg p-2 focus:outline-none focus:border-sky-500"
              >
                {sources.map(s => (
                  <option key={s.id} value={s.id}>{s.name} ({s.source_type}) - {Math.round(s.reliability_score * 100)}% reliability</option>
                ))}
              </select>
            </div>

            <div>
              <label className="text-slate-300 block mb-1 font-medium">CSV File:</label>
              <div className="border-2 border-dashed border-slate-700 hover:border-slate-500 rounded-lg p-4 text-center cursor-pointer bg-slate-900/40">
                <input
                  type="file"
                  accept=".csv"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                  className="w-full text-slate-300 file:mr-3 file:py-1.5 file:px-3 file:rounded-md file:border-0 file:text-xs file:font-semibold file:bg-sky-600 file:text-white hover:file:bg-sky-500 cursor-pointer"
                />
                {file && (
                  <div className="mt-2 text-[11px] text-sky-400 font-mono">
                    Selected: {file.name} ({(file.size / 1024).toFixed(1)} KB)
                  </div>
                )}
              </div>
            </div>

            <button
              type="submit"
              disabled={uploading || !file}
              className="w-full py-2.5 bg-sky-600 hover:bg-sky-500 disabled:bg-slate-700 text-white font-bold rounded-lg transition-colors flex items-center justify-center space-x-2"
            >
              <UploadCloud className="w-4 h-4" />
              <span>{uploading ? 'Parsing & Verifying...' : 'Upload & Ingest Dataset'}</span>
            </button>
          </form>
        </div>

        {/* Data Sources Overview (6 cols) */}
        <div className="lg:col-span-6 bg-slate-800/90 border border-slate-700/80 rounded-xl p-5 shadow-sm space-y-4">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center space-x-2">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            <span>Authorized Integrated Railway Feeds</span>
          </h3>
          <p className="text-xs text-slate-400">
            Systems feeding movement data, electronic interlocking axle counters, and timetable masters
          </p>

          <div className="space-y-2.5">
            {sources.map((s) => (
              <div key={s.id} className="p-3 bg-slate-900/70 border border-slate-700/70 rounded-lg text-xs space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-white">{s.name}</span>
                  <span className="px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800 text-[10px] font-bold">
                    {Math.round(s.reliability_score * 100)}% Reliability
                  </span>
                </div>
                <p className="text-slate-400 text-[11px]">{s.description}</p>
                <div className="flex items-center justify-between text-[10px] text-slate-500 pt-1">
                  <span>Feed Type: <b>{s.source_type}</b></span>
                  <span className="text-emerald-400">Authorized CRIS Stream</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
