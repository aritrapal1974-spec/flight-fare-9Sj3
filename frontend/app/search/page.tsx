"use client";

import { Suspense, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { FlightSearchForm } from "@/components/search/FlightSearchForm";
import { FlightCard } from "@/components/flights/FlightCard";
import { searchFlights } from "@/lib/api";
import { filterFlights, formatPrice, sortFlights } from "@/lib/flight-utils";
import { Flight, FlightFiltersState, SortOption } from "@/lib/types";

const defaultFilters: FlightFiltersState = {
  maxPrice: null,
  stops: [],
  airline: [],
};

function SearchPageContent() {
  const params = useSearchParams();
  const [flights, setFlights] = useState<Flight[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [sortKey, setSortKey] = useState<SortOption>("price_inr_asc");
  const [filters, setFilters] = useState<FlightFiltersState>(defaultFilters);

  const origin = params.get("origin") || "DEL";
  const destination = params.get("destination") || "BOM";
  const departureDate = params.get("departureDate") || "";
  const returnDate = params.get("returnDate") || undefined;
  const passengers = Number(params.get("passengers") || 1);

  const routeLabel = useMemo(
    () => `${origin} → ${destination}`,
    [origin, destination],
  );

  useEffect(() => {
    const fetchFlights = async () => {
      if (!departureDate) {
        setFlights([]);
        setError(null);
        return;
      }

      try {
        setLoading(true);
        setError(null);
        const response = await searchFlights({
          origin,
          destination,
          departureDate,
          returnDate,
          passengers,
        });
        setFlights(response.flights ?? []);
      } catch (err) {
        setFlights([]);
        setError(err instanceof Error ? err.message : "We couldn't retrieve flights right now. Please try again.");
      } finally {
        setLoading(false);
      }
    };

    fetchFlights();
  }, [origin, destination, departureDate, returnDate, passengers]);

  const availableAirlines = useMemo(
    () => Array.from(new Set(flights.map((flight) => flight.airline))).sort(),
    [flights],
  );

  const filteredFlights = useMemo(() => {
    const visibility = filterFlights(flights, filters);
    return sortFlights(visibility, sortKey);
  }, [flights, filters, sortKey]);

  const hasFilters = Boolean(filters.maxPrice || filters.stops.length || filters.airline.length);

  function toggleValue(list: string[], value: string) {
    return list.includes(value) ? list.filter((item) => item !== value) : [...list, value];
  }

  function updateStops(value: string) {
    setFilters((current) => ({ ...current, stops: toggleValue(current.stops, value) }));
  }

  function updateAirline(value: string) {
    setFilters((current) => ({ ...current, airline: toggleValue(current.airline, value) }));
  }

  return (
    <main className="min-h-screen bg-slate-950 px-4 py-6 md:px-6 lg:px-8 text-slate-100">
      <div className="mx-auto max-w-7xl">
        <div className="mb-6 rounded-2xl border border-slate-800 bg-slate-900 p-4 shadow-sm md:p-5">
          <FlightSearchForm />
        </div>

        <div className="grid gap-6 lg:grid-cols-[280px_minmax(0,1fr)]">
          <aside className="rounded-2xl border border-slate-800 bg-slate-900 p-4 shadow-sm">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-white">Filters</h2>
              {hasFilters ? (
                <button
                  type="button"
                  onClick={() => setFilters(defaultFilters)}
                  className="text-sm font-medium text-sky-400"
                >
                  Clear
                </button>
              ) : null}
            </div>

            <div className="mt-5 space-y-6">
              <div>
                <label className="mb-2 block text-sm font-medium text-slate-300">Max price (INR)</label>
                <input
                  type="number"
                  min={0}
                  step={500}
                  value={filters.maxPrice ?? ""}
                  onChange={(event) =>
                    setFilters((current) => ({
                      ...current,
                      maxPrice: event.target.value ? Number(event.target.value) : null,
                    }))
                  }
                  placeholder="No cap"
                  className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2.5 text-white outline-none transition focus:border-sky-500"
                />
              </div>

              <div>
                <p className="mb-2 text-sm font-medium text-slate-300">Stops</p>
                <div className="space-y-2">
                  {[
                    { label: "Non-stop", value: "0" },
                    { label: "1 stop", value: "1" },
                    { label: "2+ stops", value: "2" },
                  ].map((option) => (
                    <label key={option.value} className="flex items-center gap-2 text-sm text-slate-300">
                      <input
                        type="checkbox"
                        checked={filters.stops.includes(option.value)}
                        onChange={() => updateStops(option.value)}
                        className="h-4 w-4 rounded border-slate-700 bg-slate-950"
                      />
                      {option.label}
                    </label>
                  ))}
                </div>
              </div>

              <div>
                <p className="mb-2 text-sm font-medium text-slate-300">Airline</p>
                <div className="space-y-2">
                  {availableAirlines.map((airline) => (
                    <label key={airline} className="flex items-center gap-2 text-sm text-slate-300">
                      <input
                        type="checkbox"
                        checked={filters.airline.includes(airline)}
                        onChange={() => updateAirline(airline)}
                        className="h-4 w-4 rounded border-slate-700 bg-slate-950"
                      />
                      {airline}
                    </label>
                  ))}
                </div>
              </div>
            </div>
          </aside>

          <section className="space-y-4">
            <div className="rounded-2xl border border-slate-800 bg-slate-900 p-4 shadow-sm md:p-5">
              <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
                <div>
                  <p className="text-sm uppercase tracking-[0.14em] text-slate-400">Route</p>
                  <h2 className="mt-1 text-2xl font-bold text-white">{routeLabel}</h2>
                </div>
                <div className="text-sm text-slate-400">
                  {departureDate ? `Departure: ${departureDate}` : "Choose a date"}
                  {returnDate ? ` · Return: ${returnDate}` : ""}
                </div>
              </div>

              <div className="mt-4 flex flex-wrap items-center gap-3">
                <select
                  aria-label="Sort flights"
                  value={sortKey}
                  onChange={(event) => setSortKey(event.target.value as SortOption)}
                  className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm text-slate-200 outline-none transition focus:border-sky-500"
                >
                  <option value="price_inr_asc">Cheapest</option>
                  <option value="price_inr_desc">Most expensive</option>
                  <option value="duration_asc">Shortest duration</option>
                  <option value="duration_desc">Longest duration</option>
                </select>

                <span className="rounded-full bg-sky-950 border border-sky-800 px-3 py-1 text-sm font-medium text-sky-400">
                  {filteredFlights.length} results
                </span>
              </div>
            </div>

            {loading ? (
              <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6 text-center text-slate-400 shadow-sm">
                Loading flights...
              </div>
            ) : error ? (
              <div className="rounded-2xl border border-rose-800 bg-rose-950/40 p-6 text-rose-400 shadow-sm">
                {error}
              </div>
            ) : filteredFlights.length === 0 ? (
              <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6 text-center text-slate-400 shadow-sm">
                No flights found for this route and date.
              </div>
            ) : (
              <div className="space-y-4">
                {filteredFlights.map((flight) => (
                  <FlightCard key={flight.id} flight={flight} route={{ origin, destination, departureDate }} />
                ))}
              </div>
            )}
          </section>
        </div>
      </div>
    </main>
  );
}

export default function SearchPage() {
  return (
    <Suspense fallback={<div className="p-8 text-center text-slate-400">Loading search...</div>}>
      <SearchPageContent />
    </Suspense>
  );
}
