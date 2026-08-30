"use client";

import React, { useState } from "react";
import { Header } from "./components/Header";
import { MoSPIPortal } from "./components/MoSPIPortal";
import { GarudaFlightsPortal } from "./components/GarudaFlightsPortal";

export default function Home() {
  const [currentMode, setCurrentMode] = useState<"mospi" | "flights">("mospi");

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans selection:bg-cyan-500 selection:text-black">
      
      {/* Navigation Header */}
      <Header
        currentMode={currentMode}
        onModeChange={setCurrentMode}
        apixValue={104.28}
        dodChange={0.32}
      />

      {/* Main Content Area */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-8">
        {currentMode === "mospi" ? (
          <MoSPIPortal />
        ) : (
          <GarudaFlightsPortal />
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-900 bg-slate-950 py-8 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto px-4 space-y-2">
          <p className="font-semibold text-slate-400">
            GARUDA: Government Airfare Retrieval & Unified Data Analytics Platform
          </p>
          <p>
            Developed for Smart India Hackathon (SIH 2026) • Aligned with MoSPI CPI Metadata, RBI Inflation Guidelines & DGCA Statistics
          </p>
        </div>
      </footer>

    </div>
  );
}
