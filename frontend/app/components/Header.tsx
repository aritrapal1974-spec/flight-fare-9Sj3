"use client";

import React from "react";
import { Building2, Plane, Sparkles, Activity, FileText, ExternalLink } from "lucide-react";

interface HeaderProps {
  currentMode: "mospi" | "flights";
  onModeChange: (mode: "mospi" | "flights") => void;
  apixValue?: number;
  dodChange?: number;
}

export const Header: React.FC<HeaderProps> = ({
  currentMode,
  onModeChange,
  apixValue = 104.28,
  dodChange = 0.32,
}) => {
  return (
    <header className="sticky top-0 z-50 bg-slate-900/95 backdrop-blur border-b border-slate-800 text-white shadow-xl">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          
          {/* Logo and Title */}
          <div className="flex items-center space-x-3">
            <div className="h-10 w-10 rounded-xl bg-gradient-to-tr from-blue-600 via-indigo-500 to-cyan-400 flex items-center justify-center shadow-lg shadow-indigo-500/25">
              {currentMode === "mospi" ? (
                <Building2 className="w-5 h-5 text-white" />
              ) : (
                <Plane className="w-5 h-5 text-white" />
              )}
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="font-black text-lg tracking-tight bg-gradient-to-r from-white via-slate-100 to-slate-300 bg-clip-text text-transparent">
                  GARUDA
                </span>
                <span className="text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded-full bg-blue-500/10 text-blue-400 border border-blue-500/20">
                  SIH 2026
                </span>
              </div>
              <p className="text-xs text-slate-400">
                Government Airfare Retrieval & Unified Data Analytics
              </p>
            </div>
          </div>

          {/* Mode Switcher Tabs */}
          <div className="flex items-center bg-slate-950/80 p-1 rounded-xl border border-slate-800 shadow-inner">
            <button
              onClick={() => onModeChange("mospi")}
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
                currentMode === "mospi"
                  ? "bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-md shadow-blue-500/20 font-semibold"
                  : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/50"
              }`}
            >
              <Building2 className="w-4 h-4" />
              <span>🏛️ MoSPI & RBI Mode (APIx)</span>
            </button>

            <button
              onClick={() => onModeChange("flights")}
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
                currentMode === "flights"
                  ? "bg-gradient-to-r from-indigo-600 to-cyan-600 text-white shadow-md shadow-cyan-500/20 font-semibold"
                  : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/50"
              }`}
            >
              <Plane className="w-4 h-4" />
              <span>✈️ GARUDA Flight AI & Forecast</span>
              <span className="flex h-2 w-2 relative">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-cyan-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-cyan-500"></span>
              </span>
            </button>
          </div>

          {/* Right Status / Ticker */}
          <div className="hidden md:flex items-center space-x-4">
            <div className="bg-slate-800/80 border border-slate-700/60 rounded-xl px-3 py-1.5 flex items-center space-x-3">
              <div className="text-right">
                <div className="text-[10px] uppercase font-semibold text-slate-400">Live APIx Index</div>
                <div className="text-sm font-bold text-emerald-400 flex items-center space-x-1">
                  <span>{apixValue.toFixed(2)}</span>
                  <span className={`text-[10px] ${dodChange >= 0 ? "text-rose-400" : "text-emerald-400"}`}>
                    ({dodChange >= 0 ? `+${dodChange}%` : `${dodChange}%`})
                  </span>
                </div>
              </div>
              <div className="h-6 w-px bg-slate-700"></div>
              <a
                href="http://127.0.0.1:8000/docs"
                target="_blank"
                rel="noreferrer"
                className="text-xs text-blue-400 hover:text-blue-300 flex items-center space-x-1 font-medium transition-colors"
              >
                <Activity className="w-3.5 h-3.5" />
                <span>API Docs</span>
                <ExternalLink className="w-2.5 h-2.5" />
              </a>
            </div>
          </div>

        </div>
      </div>
    </header>
  );
};
