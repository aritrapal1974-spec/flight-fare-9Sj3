"use client";

import React, { useState, useEffect, useCallback } from "react";
import {
  Plane,
  ArrowRight,
  ArrowLeftRight,
  Calendar,
  Sparkles,
  TrendingUp,
  TrendingDown,
  Clock,
  ShieldCheck,
  Leaf,
  Bell,
  Check,
  ChevronDown,
  ChevronUp,
  SlidersHorizontal,
  Info,
  Filter,
  ExternalLink,
  AlertCircle,
} from "lucide-react";

const API_BASE = "http://127.0.0.1:8000/api";

const AIRPORTS = [
  { code: "DEL", city: "Delhi", name: "Indira Gandhi Int'l (DEL)" },
  { code: "BOM", city: "Mumbai", name: "Chhatrapati Shivaji Int'l (BOM)" },
  { code: "BLR", city: "Bengaluru", name: "Kempegowda Int'l (BLR)" },
  { code: "CCU", city: "Kolkata", name: "Netaji Subhash Chandra Bose (CCU)" },
  { code: "HYD", city: "Hyderabad", name: "Rajiv Gandhi Int'l (HYD)" },
  { code: "MAA", city: "Chennai", name: "Chennai Int'l (MAA)" },
  { code: "PNQ", city: "Pune", name: "Pune Airport (PNQ)" },
  { code: "GOI", city: "Goa", name: "Goa Dabolim / Mopa (GOI)" },
];

export const GarudaFlightsPortal: React.FC = () => {
  const [origin, setOrigin] = useState<string>("DEL");
  const [destination, setDestination] = useState<string>("BOM");
  const [departureDate, setDepartureDate] = useState<string>("");
  const [sortTab, setSortTab] = useState<"best" | "cheapest" | "fastest">("best");
  
  // Filters
  const [maxStops, setMaxStops] = useState<number | null>(null);
  const [selectedAirline, setSelectedAirline] = useState<string>("");
  
  // State
  const [loading, setLoading] = useState<boolean>(false);
  const [flightResults, setFlightResults] = useState<any>(null);
  const [buyWaitData, setBuyWaitData] = useState<any>(null);
  const [forecast30d, setForecast30d] = useState<any[]>([]);
  const [expandedFlightId, setExpandedFlightId] = useState<number | null>(null);
  
  // Alert modal
  const [alertModalOpen, setAlertModalOpen] = useState<boolean>(false);
  const [alertEmail, setAlertEmail] = useState<string>("");
  const [alertTargetPrice, setAlertTargetPrice] = useState<string>("5000");
  const [alertSuccess, setAlertSuccess] = useState<boolean>(false);

  // Booking redirect & provider notice modal
  const [bookingModal, setBookingModal] = useState<{
    isOpen: boolean;
    flight: any | null;
    status: "redirecting" | "unavailable";
    bookingUrl?: string | null;
  }>({
    isOpen: false,
    flight: null,
    status: "redirecting",
    bookingUrl: null,
  });
  const [isProcessingBooking, setIsProcessingBooking] = useState<boolean>(false);

  // Set default departure date to 7 days ahead on client mount
  useEffect(() => {
    const d = new Date();
    d.setDate(d.getDate() + 7);
    const dateStr = d.toISOString().split("T")[0];
    setDepartureDate(dateStr);
  }, []);

  // Keyboard accessibility for modal dismissal
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        if (bookingModal.isOpen) {
          setBookingModal({ isOpen: false, flight: null, status: "redirecting", bookingUrl: null });
          setIsProcessingBooking(false);
        }
        if (alertModalOpen) {
          setAlertModalOpen(false);
        }
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [bookingModal.isOpen, alertModalOpen]);

  const searchFlights = useCallback(async () => {
    if (!origin || !destination) return;
    setLoading(true);
    try {
      // 1. Search Flights
      let searchUrl = `${API_BASE}/flights/search?origin=${origin}&destination=${destination}&sort=${sortTab}`;
      if (departureDate) searchUrl += `&departure_date=${departureDate}`;
      if (maxStops !== null) searchUrl += `&max_stops=${maxStops}`;
      if (selectedAirline) searchUrl += `&airline=${selectedAirline}`;

      const res = await fetch(searchUrl).then((r) => r.json());
      if (res.success) setFlightResults(res);

      // 2. Buy vs Wait Advisor
      const bwUrl = `${API_BASE}/predict/buy-vs-wait?origin=${origin}&destination=${destination}&departure_date=${departureDate || "2026-09-05"}`;
      const bwRes = await fetch(bwUrl).then((r) => r.json());
      if (bwRes.success) setBuyWaitData(bwRes.recommendation);

      // 3. 30-Day Lowest Fare Forecast
      const fcUrl = `${API_BASE}/predict/forecast-30d?origin=${origin}&destination=${destination}`;
      const fcRes = await fetch(fcUrl).then((r) => r.json());
      if (fcRes.success) setForecast30d(fcRes.forecast);
    } catch (e) {
      console.error("Flight search error:", e);
    } finally {
      setLoading(false);
    }
  }, [origin, destination, departureDate, sortTab, maxStops, selectedAirline]);

  useEffect(() => {
    if (departureDate) {
      searchFlights();
    }
  }, [searchFlights, departureDate]);

  const handleSwapAirports = () => {
    const temp = origin;
    setOrigin(destination);
    setDestination(temp);
  };

  const handleBookingClick = (flight: any) => {
    if (isProcessingBooking) return;
    setIsProcessingBooking(true);

    // Inspect if flight object contains a pre-existing valid booking URL or link
    const candidateUrl =
      flight.booking_url ||
      flight.url ||
      flight.deeplink ||
      flight.booking_link ||
      flight.link ||
      null;

    const hasValidUrl =
      typeof candidateUrl === "string" &&
      (candidateUrl.startsWith("http://") || candidateUrl.startsWith("https://"));

    if (hasValidUrl) {
      setBookingModal({
        isOpen: true,
        flight,
        status: "redirecting",
        bookingUrl: candidateUrl,
      });

      // Brief confirmation display before opening provider
      setTimeout(() => {
        window.open(candidateUrl, "_blank", "noopener,noreferrer");
        setIsProcessingBooking(false);
      }, 1600);
    } else {
      setBookingModal({
        isOpen: true,
        flight,
        status: "unavailable",
        bookingUrl: null,
      });
      setIsProcessingBooking(false);
    }
  };

  const handleCreateAlert = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!alertEmail) return;
    try {
      await fetch(`${API_BASE}/alerts/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          origin,
          destination,
          departure_date: departureDate,
          target_price_inr: parseFloat(alertTargetPrice) || 5000,
          user_email: alertEmail,
        }),
      });
      setAlertSuccess(true);
      setTimeout(() => {
        setAlertSuccess(false);
        setAlertModalOpen(false);
      }, 2000);
    } catch (err) {
      console.error("Alert creation failed:", err);
    }
  };

  const getAirlineBadge = (airline: string) => {
    switch (airline) {
      case "IndiGo":
        return "bg-blue-600/10 text-blue-400 border-blue-500/20";
      case "Air India":
        return "bg-rose-600/10 text-rose-400 border-rose-500/20";
      case "Akasa Air":
        return "bg-orange-600/10 text-orange-400 border-orange-500/20";
      case "SpiceJet":
        return "bg-red-600/10 text-red-400 border-red-500/20";
      default:
        return "bg-slate-700/30 text-slate-300 border-slate-700";
    }
  };

  return (
    <div className="space-y-8 pb-16">
      
      {/* Search Header Container */}
      <div className="bg-gradient-to-b from-slate-900 to-slate-950 border border-slate-800 rounded-3xl p-6 sm:p-8 shadow-2xl space-y-6">
        
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 text-xs font-semibold uppercase tracking-wider mb-2">
              <Sparkles className="w-3.5 h-3.5" />
              <span>GARUDA Flight Intelligence Engine</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white flex items-center space-x-3">
              <Plane className="w-7 h-7 text-cyan-400" />
              <span>GARUDA: Smart Flight Search & Fare Forecasting</span>
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Government Airfare Retrieval & Unified Data Analytics platform with multi-factor optimal flight ranking and AI-driven Buy vs Wait forecasting.
            </p>
          </div>

          <button
            onClick={() => setAlertModalOpen(true)}
            className="flex items-center space-x-2 px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-semibold transition-all shadow-md"
          >
            <Bell className="w-3.5 h-3.5 text-amber-400" />
            <span>Track Price Drops</span>
          </button>
        </div>

        {/* Airport & Date Inputs Row */}
        <div className="grid grid-cols-1 md:grid-cols-12 gap-3 items-center">
          
          {/* Origin */}
          <div className="md:col-span-4 bg-slate-950/80 border border-slate-700/80 rounded-2xl p-3 focus-within:border-cyan-500 transition-all">
            <label className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">From (Origin)</label>
            <select
              value={origin}
              onChange={(e) => setOrigin(e.target.value)}
              className="w-full bg-transparent text-white font-bold text-sm focus:outline-none cursor-pointer mt-0.5"
            >
              {AIRPORTS.map((a) => (
                <option key={a.code} value={a.code} className="bg-slate-900 text-white">
                  {a.name}
                </option>
              ))}
            </select>
          </div>

          {/* Swap Button */}
          <div className="md:col-span-1 flex justify-center">
            <button
              onClick={handleSwapAirports}
              className="p-2.5 rounded-full bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white border border-slate-700 shadow-md transition-all"
              title="Swap Origin and Destination"
            >
              <ArrowLeftRight className="w-4 h-4" />
            </button>
          </div>

          {/* Destination */}
          <div className="md:col-span-4 bg-slate-950/80 border border-slate-700/80 rounded-2xl p-3 focus-within:border-cyan-500 transition-all">
            <label className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">To (Destination)</label>
            <select
              value={destination}
              onChange={(e) => setDestination(e.target.value)}
              className="w-full bg-transparent text-white font-bold text-sm focus:outline-none cursor-pointer mt-0.5"
            >
              {AIRPORTS.map((a) => (
                <option key={a.code} value={a.code} className="bg-slate-900 text-white">
                  {a.name}
                </option>
              ))}
            </select>
          </div>

          {/* Departure Date */}
          <div className="md:col-span-3 bg-slate-950/80 border border-slate-700/80 rounded-2xl p-3 focus-within:border-cyan-500 transition-all">
            <label className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Departure Date</label>
            <input
              type="date"
              value={departureDate}
              onChange={(e) => setDepartureDate(e.target.value)}
              className="w-full bg-transparent text-white font-bold text-sm focus:outline-none cursor-pointer mt-0.5"
            />
          </div>

        </div>

      </div>

      {/* AI "Buy Now vs Wait" Recommendation Card */}
      {buyWaitData && (
        <div className="bg-gradient-to-r from-slate-900 via-slate-900 to-indigo-950/70 border border-slate-800 rounded-3xl p-6 sm:p-8 shadow-2xl relative overflow-hidden">
          <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6">
            
            {/* Left Advisor Message */}
            <div className="space-y-3 max-w-2xl">
              <div className="flex items-center space-x-2">
                <div className="p-1.5 rounded-lg bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                  <Sparkles className="w-4 h-4" />
                </div>
                <span className="text-xs font-bold uppercase tracking-wider text-indigo-300">
                  GARUDA AI Fare Intelligence Advisor
                </span>
                <span className={`px-2.5 py-0.5 rounded-full text-xs font-black uppercase tracking-wider border ${
                  buyWaitData.action_code === "buy_now"
                    ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20"
                    : "bg-amber-500/10 text-amber-400 border-amber-500/20"
                }`}>
                  {buyWaitData.action}
                </span>
              </div>

              <h2 className="text-xl font-bold text-white tracking-tight">
                {buyWaitData.advice_summary}
              </h2>

              <div className="flex flex-wrap items-center gap-4 text-xs text-slate-400">
                <div className="flex items-center space-x-1.5">
                  <span className="font-semibold text-slate-200">Surge Probability:</span>
                  <span className="text-rose-400 font-bold">{buyWaitData.surge_probability_pct}%</span>
                </div>
                <div className="flex items-center space-x-1.5">
                  <span className="font-semibold text-slate-200">Drop Probability:</span>
                  <span className="text-emerald-400 font-bold">{buyWaitData.drop_probability_pct}%</span>
                </div>
                <div className="flex items-center space-x-1.5">
                  <span className="font-semibold text-slate-200">Expected Shift:</span>
                  <span className={`font-bold ${buyWaitData.expected_price_change_inr > 0 ? "text-rose-400" : "text-emerald-400"}`}>
                    {buyWaitData.expected_price_change_inr > 0 ? `+₹${buyWaitData.expected_price_change_inr}` : `-₹${Math.abs(buyWaitData.expected_price_change_inr)}`}
                  </span>
                </div>
              </div>
            </div>

            {/* Right Confidence Meter */}
            <div className="bg-slate-950/80 border border-slate-800 p-5 rounded-2xl flex flex-col items-center justify-center min-w-[200px] text-center shadow-inner">
              <div className="text-[10px] font-bold uppercase tracking-wider text-slate-400">AI Confidence Score</div>
              <div className="text-3xl font-black text-white mt-1">
                {buyWaitData.confidence_score}%
              </div>
              <div className="w-full bg-slate-800 h-2 rounded-full mt-3 overflow-hidden">
                <div
                  style={{ width: `${buyWaitData.confidence_score}%` }}
                  className="bg-gradient-to-r from-blue-500 to-emerald-400 h-full rounded-full"
                ></div>
              </div>
              <span className="text-[10px] text-slate-500 mt-1.5 font-medium">Trained on 6,300+ Indian Carrier Quotes</span>
            </div>

          </div>

          {/* 7-Day Projected Fare Curve */}
          {buyWaitData.projected_7d_curve && (
            <div className="mt-6 pt-5 border-t border-slate-800/80">
              <div className="text-xs font-semibold text-slate-400 mb-3 flex items-center space-x-1.5">
                <Clock className="w-3.5 h-3.5 text-slate-500" />
                <span>GARUDA 7-Day Projected Price Trajectory (If Booking is Delayed):</span>
              </div>
              <div className="grid grid-cols-7 gap-2">
                {buyWaitData.projected_7d_curve.map((pt: any, i: number) => (
                  <div key={i} className="bg-slate-950/60 border border-slate-800/60 p-2.5 rounded-xl text-center">
                    <div className="text-[10px] text-slate-400 font-medium">{pt.day}</div>
                    <div className="text-xs font-bold text-white mt-1">₹{pt.estimated_price?.toLocaleString()}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

        </div>
      )}

      {/* 30-Day Lowest Fare Forecast Calendar Matrix */}
      {forecast30d.length > 0 && (
        <div className="bg-slate-900/90 border border-slate-800 rounded-3xl p-6 sm:p-8 shadow-2xl space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-white flex items-center space-x-2">
                <Calendar className="w-4 h-4 text-cyan-400" />
                <span>GARUDA 30-Day Low Fare Forecast Calendar</span>
              </h3>
              <p className="text-xs text-slate-400 mt-0.5">
                Day-by-day forecasted lowest fare for {origin} ↔ {destination}. Click any date to switch departure.
              </p>
            </div>
            <div className="flex items-center space-x-3 text-[11px] text-slate-400">
              <span className="flex items-center space-x-1">
                <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
                <span>Low Fare Window</span>
              </span>
              <span className="flex items-center space-x-1">
                <span className="w-2 h-2 rounded-full bg-rose-400"></span>
                <span>Peak / Weekend</span>
              </span>
            </div>
          </div>

          <div className="grid grid-cols-3 sm:grid-cols-6 lg:grid-cols-10 gap-2 overflow-x-auto pt-2">
            {forecast30d.map((fc) => (
              <button
                key={fc.date}
                onClick={() => setDepartureDate(fc.date)}
                className={`p-2.5 rounded-xl border text-center transition-all ${
                  departureDate === fc.date
                    ? "bg-cyan-500/20 border-cyan-400 shadow-md shadow-cyan-500/20 ring-1 ring-cyan-400"
                    : fc.fare_category === "Cheapest"
                    ? "bg-emerald-950/30 border-emerald-500/30 hover:border-emerald-400"
                    : "bg-slate-950/60 border-slate-800 hover:border-slate-700"
                }`}
              >
                <div className="text-[10px] font-semibold text-slate-400">{fc.day_name}</div>
                <div className="text-xs font-bold text-slate-200 mt-0.5">{fc.formatted_date}</div>
                <div className={`text-xs font-black mt-1 ${
                  fc.fare_category === "Cheapest" ? "text-emerald-400" : (fc.fare_category === "High" ? "text-rose-400" : "text-white")
                }`}>
                  ₹{fc.predicted_lowest_fare?.toLocaleString()}
                </div>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Flight Search Results & Ranking Tabs */}
      <div className="space-y-5">
        
        {/* Category Tabs: Best / Cheapest / Fastest */}
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-b border-slate-800 pb-4">
          <div className="flex items-center space-x-2 bg-slate-950/80 p-1 rounded-xl border border-slate-800">
            <button
              onClick={() => setSortTab("best")}
              className={`px-4 py-2 rounded-lg text-xs font-bold transition-all ${
                sortTab === "best"
                  ? "bg-blue-600 text-white shadow-md shadow-blue-500/20"
                  : "text-slate-400 hover:text-white"
              }`}
            >
              ⭐ Best Flights (GARUDA Utility)
            </button>
            <button
              onClick={() => setSortTab("cheapest")}
              className={`px-4 py-2 rounded-lg text-xs font-bold transition-all ${
                sortTab === "cheapest"
                  ? "bg-emerald-600 text-white shadow-md shadow-emerald-500/20"
                  : "text-slate-400 hover:text-white"
              }`}
            >
              💰 Cheapest (From ₹{flightResults?.cheapest_price_inr?.toLocaleString() || "3,950"})
            </button>
            <button
              onClick={() => setSortTab("fastest")}
              className={`px-4 py-2 rounded-lg text-xs font-bold transition-all ${
                sortTab === "fastest"
                  ? "bg-indigo-600 text-white shadow-md shadow-indigo-500/20"
                  : "text-slate-400 hover:text-white"
              }`}
            >
              ⚡ Fastest ({flightResults?.fastest_duration || "2h 15m"})
            </button>
          </div>

          {/* Quick Filters */}
          <div className="flex items-center space-x-3 text-xs text-slate-400">
            <Filter className="w-3.5 h-3.5 text-slate-500" />
            <select
              value={maxStops === null ? "all" : maxStops.toString()}
              onChange={(e) => setMaxStops(e.target.value === "all" ? null : parseInt(e.target.value))}
              className="bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 text-xs focus:outline-none"
            >
              <option value="all">All Stops</option>
              <option value="0">Non-stop Only</option>
              <option value="1">Up to 1 Stop</option>
            </select>

            <select
              value={selectedAirline}
              onChange={(e) => setSelectedAirline(e.target.value)}
              className="bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 text-xs focus:outline-none"
            >
              <option value="">All Airlines</option>
              <option value="IndiGo">IndiGo</option>
              <option value="Air India">Air India</option>
              <option value="Akasa Air">Akasa Air</option>
              <option value="SpiceJet">SpiceJet</option>
            </select>
          </div>
        </div>

        {/* Flight Cards List */}
        {loading ? (
          <div className="p-12 text-center text-slate-400 text-sm">
            <div className="animate-spin w-8 h-8 border-4 border-cyan-500 border-t-transparent rounded-full mx-auto mb-3"></div>
            Searching GARUDA multi-carrier inventory and computing ranking scores...
          </div>
        ) : flightResults?.flights?.length > 0 ? (
          <div className="space-y-3">
            {flightResults.flights.map((flight: any) => {
              const isExpanded = expandedFlightId === flight.id;
              return (
                <div
                  key={flight.id}
                  className="bg-slate-900/90 hover:bg-slate-900 border border-slate-800/90 rounded-2xl p-5 shadow-xl transition-all"
                >
                  <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                    
                    {/* Airline & Flight Number */}
                    <div className="flex items-center space-x-3.5 min-w-[180px]">
                      <div className="w-10 h-10 rounded-xl bg-slate-800 flex items-center justify-center font-black text-sm text-cyan-400 border border-slate-700">
                        {flight.airline_code || "6E"}
                      </div>
                      <div>
                        <div className="flex items-center space-x-2">
                          <span className="font-bold text-white text-sm">{flight.airline}</span>
                          <span className={`text-[10px] px-2 py-0.5 rounded-full font-semibold border ${getAirlineBadge(flight.airline)}`}>
                            {flight.flight_number}
                          </span>
                        </div>
                        <div className="text-[10px] text-slate-400 mt-0.5">{flight.cabin_class || "Economy"}</div>
                      </div>
                    </div>

                    {/* Flight Timings & Duration */}
                    <div className="flex items-center space-x-6">
                      <div className="text-right">
                        <div className="text-base font-bold text-white">{flight.departure_time}</div>
                        <div className="text-[10px] text-slate-400 font-semibold">{flight.origin}</div>
                      </div>

                      <div className="flex flex-col items-center">
                        <div className="text-[10px] text-slate-400 font-medium mb-1">{flight.duration}</div>
                        <div className="relative flex items-center">
                          <div className="w-24 h-0.5 bg-slate-700"></div>
                          <div className="absolute right-0 w-1.5 h-1.5 rounded-full bg-cyan-400"></div>
                        </div>
                        <div className="text-[10px] font-semibold mt-1">
                          {flight.stops === 0 ? (
                            <span className="text-emerald-400">Non-stop</span>
                          ) : (
                            <span className="text-amber-400">{flight.stops} Stop ({flight.layover_city || "HYD"})</span>
                          )}
                        </div>
                      </div>

                      <div>
                        <div className="text-base font-bold text-white">{flight.arrival_time}</div>
                        <div className="text-[10px] text-slate-400 font-semibold">{flight.destination}</div>
                      </div>
                    </div>

                    {/* Carbon Footprint */}
                    <div className="hidden lg:flex items-center space-x-1.5 text-xs text-slate-400">
                      <Leaf className="w-3.5 h-3.5 text-emerald-400" />
                      <span>{flight.co2_emissions_kg} kg CO₂</span>
                    </div>

                    {/* Price & Action */}
                    <div className="flex items-center justify-between md:justify-end space-x-4">
                      <div className="text-right">
                        <div className="text-xl font-black text-white tracking-tight">
                          ₹{flight.price_inr?.toLocaleString()}
                        </div>
                        <div className="text-[10px] text-emerald-400 font-semibold">Taxes Included</div>
                      </div>

                      <button
                        onClick={() => setExpandedFlightId(isExpanded ? null : flight.id)}
                        className="p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 transition-colors"
                        title="Flight details"
                      >
                        {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                      </button>
                    </div>

                  </div>

                  {/* Expanded Leg Details */}
                  {isExpanded && (
                    <div className="mt-4 pt-4 border-t border-slate-800 text-xs text-slate-300 space-y-3 bg-slate-950/40 p-4 rounded-xl">
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div>
                          <div className="font-semibold text-slate-400 uppercase text-[10px]">Flight Details</div>
                          <div className="text-white mt-1">{flight.airline} ({flight.flight_number})</div>
                          <div className="text-slate-400 text-[11px] mt-0.5">Aircraft: Airbus A320neo / Boeing 737 MAX</div>
                        </div>

                        <div>
                          <div className="font-semibold text-slate-400 uppercase text-[10px]">Baggage Allowance</div>
                          <div className="text-white mt-1">Cabin: 7 kg included</div>
                          <div className="text-white">Check-in: 15 kg (1 piece)</div>
                        </div>

                        <div>
                          <div className="font-semibold text-slate-400 uppercase text-[10px]">Eco Impact & Amenities</div>
                          <div className="text-emerald-400 mt-1 flex items-center space-x-1">
                            <Leaf className="w-3.5 h-3.5" />
                            <span>12% lower emissions than average</span>
                          </div>
                          <div className="text-slate-400 text-[11px] mt-0.5">In-flight power & USB port</div>
                        </div>
                      </div>

                      <div className="flex justify-end pt-2">
                        <button
                          onClick={() => handleBookingClick(flight)}
                          disabled={isProcessingBooking}
                          className="px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white font-bold text-xs shadow-lg shadow-blue-500/20 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-1.5"
                        >
                          <span>Continue to {flight.airline} →</span>
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        ) : (
          <div className="p-12 text-center text-slate-400 text-sm bg-slate-900/50 rounded-2xl border border-slate-800">
            No flights found matching the selected filters.
          </div>
        )}

      </div>

      {/* Booking Redirect & Provider Notice Modal */}
      {bookingModal.isOpen && bookingModal.flight && (
        <div 
          className="fixed inset-0 z-50 bg-black/75 backdrop-blur-sm flex items-center justify-center p-4"
          role="dialog"
          aria-modal="true"
          aria-labelledby="booking-modal-title"
        >
          <div className="bg-slate-900 border border-slate-800 rounded-3xl p-6 sm:p-8 max-w-md w-full shadow-2xl space-y-5">
            
            {bookingModal.status === "redirecting" ? (
              <>
                <div className="flex items-center space-x-3">
                  <div className="p-3 rounded-2xl bg-blue-500/10 text-blue-400 border border-blue-500/20">
                    <ExternalLink className="w-6 h-6 animate-pulse" />
                  </div>
                  <div>
                    <h3 id="booking-modal-title" className="text-lg font-bold text-white leading-tight">
                      You&apos;re being redirected to {bookingModal.flight.airline} to complete your booking.
                    </h3>
                  </div>
                </div>

                <div className="p-4 rounded-2xl bg-slate-950/70 border border-slate-800 space-y-2">
                  <div className="flex justify-between items-center text-xs">
                    <span className="text-slate-400">Flight:</span>
                    <span className="font-bold text-white">{bookingModal.flight.airline} ({bookingModal.flight.flight_number})</span>
                  </div>
                  <div className="flex justify-between items-center text-xs">
                    <span className="text-slate-400">Route:</span>
                    <span className="font-semibold text-slate-200">{bookingModal.flight.origin} → {bookingModal.flight.destination}</span>
                  </div>
                  <div className="flex justify-between items-center text-xs">
                    <span className="text-slate-400">Discovered Fare:</span>
                    <span className="font-bold text-emerald-400">₹{bookingModal.flight.price_inr?.toLocaleString()}</span>
                  </div>
                </div>

                <div className="text-xs text-slate-400 bg-blue-950/30 border border-blue-900/40 p-3 rounded-xl flex items-start space-x-2">
                  <Info className="w-4 h-4 text-blue-400 shrink-0 mt-0.5" />
                  <p className="leading-relaxed">
                    GARUDA provides fare intelligence. Booking and payment are completed with the airline.
                  </p>
                </div>

                <div className="flex items-center justify-between pt-2">
                  <span className="text-[11px] text-slate-500 flex items-center space-x-1.5">
                    <span className="w-2 h-2 rounded-full bg-blue-400 animate-ping"></span>
                    <span>Opening provider window...</span>
                  </span>
                  <button
                    type="button"
                    onClick={() => {
                      if (bookingModal.bookingUrl) {
                        window.open(bookingModal.bookingUrl, "_blank", "noopener,noreferrer");
                      }
                      setBookingModal({ isOpen: false, flight: null, status: "redirecting", bookingUrl: null });
                      setIsProcessingBooking(false);
                    }}
                    className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold"
                  >
                    Proceed Now
                  </button>
                </div>
              </>
            ) : (
              <>
                <div className="flex items-center space-x-3">
                  <div className="p-3 rounded-2xl bg-amber-500/10 text-amber-400 border border-amber-500/20">
                    <AlertCircle className="w-6 h-6" />
                  </div>
                  <div>
                    <h3 id="booking-modal-title" className="text-lg font-bold text-white leading-tight">
                      Booking link unavailable for this flight.
                    </h3>
                  </div>
                </div>

                <div className="p-4 rounded-2xl bg-slate-950/70 border border-slate-800 space-y-2 text-xs text-slate-300">
                  <div className="flex justify-between items-center">
                    <span className="text-slate-400">Carrier:</span>
                    <span className="font-bold text-white">{bookingModal.flight.airline} ({bookingModal.flight.flight_number})</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-slate-400">Route:</span>
                    <span className="font-semibold text-slate-200">{bookingModal.flight.origin} → {bookingModal.flight.destination}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-slate-400">Tracked Fare:</span>
                    <span className="font-bold text-emerald-400">₹{bookingModal.flight.price_inr?.toLocaleString()}</span>
                  </div>
                </div>

                <div className="text-xs text-slate-400 bg-slate-950/50 border border-slate-800/80 p-3 rounded-xl space-y-1.5">
                  <p className="leading-relaxed font-medium text-slate-300">
                    GARUDA provides fare intelligence. Booking and payment are completed with the airline.
                  </p>
                  <p className="text-[11px] text-slate-500">
                    A direct booking URL was not provided in this flight&apos;s fare record. Please visit {bookingModal.flight.airline}&apos;s official portal directly to complete your booking.
                  </p>
                </div>

                <div className="flex justify-end pt-2">
                  <button
                    type="button"
                    onClick={() => {
                      setBookingModal({ isOpen: false, flight: null, status: "redirecting", bookingUrl: null });
                      setIsProcessingBooking(false);
                    }}
                    className="px-5 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-bold transition-colors"
                  >
                    Close & Stay on GARUDA
                  </button>
                </div>
              </>
            )}

          </div>
        </div>
      )}

      {/* Price Alert Subscription Modal */}
      {alertModalOpen && (
        <div 
          className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4"
          role="dialog"
          aria-modal="true"
          aria-labelledby="alert-modal-title"
        >
          <div className="bg-slate-900 border border-slate-800 rounded-3xl p-6 sm:p-8 max-w-md w-full shadow-2xl space-y-5">
            <div className="flex items-center space-x-3">
              <div className="p-2 rounded-xl bg-amber-500/10 text-amber-400 border border-amber-500/20">
                <Bell className="w-5 h-5" />
              </div>
              <div>
                <h3 id="alert-modal-title" className="text-lg font-bold text-white">Create Price Drop Alert</h3>
                <p className="text-xs text-slate-400">Receive a GARUDA automated alert when fares for {origin} ↔ {destination} drop.</p>
              </div>
            </div>

            {alertSuccess ? (
              <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-bold text-center flex items-center justify-center space-x-2">
                <Check className="w-4 h-4" />
                <span>Price alert created successfully! Monitoring fares...</span>
              </div>
            ) : (
              <form onSubmit={handleCreateAlert} className="space-y-4">
                <div>
                  <label className="text-xs font-semibold text-slate-400 block mb-1">Your Email Address</label>
                  <input
                    type="email"
                    required
                    placeholder="name@example.com"
                    value={alertEmail}
                    onChange={(e) => setAlertEmail(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 text-white rounded-xl px-3.5 py-2.5 text-xs focus:ring-2 focus:ring-cyan-500 focus:outline-none"
                  />
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-400 block mb-1">Target Price (INR)</label>
                  <input
                    type="number"
                    required
                    value={alertTargetPrice}
                    onChange={(e) => setAlertTargetPrice(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 text-white rounded-xl px-3.5 py-2.5 text-xs focus:ring-2 focus:ring-cyan-500 focus:outline-none"
                  />
                </div>

                <div className="flex items-center justify-end space-x-3 pt-2">
                  <button
                    type="button"
                    onClick={() => setAlertModalOpen(false)}
                    className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white text-xs font-bold shadow-lg shadow-blue-500/20"
                  >
                    Activate Alert
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}

    </div>
  );
};
