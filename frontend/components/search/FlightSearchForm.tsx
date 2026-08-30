"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useMemo, useState } from "react";

interface FormState {
  origin: string;
  destination: string;
  departureDate: string;
  returnDate: string;
  passengers: number;
  tripType: "one-way" | "round-trip";
}

const initialState: FormState = {
  origin: "MAA",
  destination: "BOM",
  departureDate: "",
  returnDate: "",
  passengers: 1,
  tripType: "one-way",
};

export function FlightSearchForm() {
  const router = useRouter();
  const [form, setForm] = useState<FormState>(initialState);
  const [error, setError] = useState<string | null>(null);

  const today = useMemo(() => new Date().toISOString().split("T")[0], []);

  function updateField<K extends keyof FormState>(key: K, value: FormState[K]) {
    setForm((current) => ({ ...current, [key]: value }));
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);

    const origin = form.origin.trim().toUpperCase();
    const destination = form.destination.trim().toUpperCase();

    if (!origin || !destination) {
      setError("Please enter both origin and destination airports.");
      return;
    }

    if (origin.length !== 3 || destination.length !== 3) {
      setError("Airport codes should be 3 characters like MAA, BOM, DEL.");
      return;
    }

    if (origin === destination) {
      setError("Origin and destination cannot be the same airport.");
      return;
    }

    if (!form.departureDate) {
      setError("Please select a departure date.");
      return;
    }

    if (form.tripType === "round-trip" && !form.returnDate) {
      setError("Please select a return date for round-trip journeys.");
      return;
    }

    const params = new URLSearchParams({
      origin,
      destination,
      departureDate: form.departureDate,
      passengers: String(form.passengers),
      tripType: form.tripType,
    });

    if (form.tripType === "round-trip" && form.returnDate) {
      params.set("returnDate", form.returnDate);
    }

    router.push(`/search?${params.toString()}`);
  }

  return (
    <form onSubmit={onSubmit} className="rounded-3xl border border-slate-200 bg-white p-4 shadow-sm md:p-6">
      <div className="mb-5 flex flex-wrap gap-3">
        <label className="inline-flex items-center gap-2 text-sm font-medium text-slate-700">
          <input
            type="radio"
            checked={form.tripType === "one-way"}
            onChange={() => updateField("tripType", "one-way")}
            className="h-4 w-4"
          />
          One-way
        </label>
        <label className="inline-flex items-center gap-2 text-sm font-medium text-slate-700">
          <input
            type="radio"
            checked={form.tripType === "round-trip"}
            onChange={() => updateField("tripType", "round-trip")}
            className="h-4 w-4"
          />
          Round-trip
        </label>
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        <label className="block text-sm font-medium text-slate-700">
          From airport
          <input
            aria-label="From airport"
            value={form.origin}
            onChange={(event) => updateField("origin", event.target.value)}
            placeholder="MAA"
            maxLength={3}
            className="mt-2 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-base outline-none ring-0 transition focus:border-sky-500 focus:bg-white"
          />
        </label>

        <label className="block text-sm font-medium text-slate-700">
          To airport
          <input
            aria-label="To airport"
            value={form.destination}
            onChange={(event) => updateField("destination", event.target.value)}
            placeholder="BOM"
            maxLength={3}
            className="mt-2 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-base outline-none ring-0 transition focus:border-sky-500 focus:bg-white"
          />
        </label>

        <label className="block text-sm font-medium text-slate-700">
          Departure date
          <input
            aria-label="Departure date"
            type="date"
            min={today}
            value={form.departureDate}
            onChange={(event) => updateField("departureDate", event.target.value)}
            className="mt-2 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-base outline-none ring-0 transition focus:border-sky-500 focus:bg-white"
          />
        </label>

        <label className="block text-sm font-medium text-slate-700">
          Return
          <input
            aria-label="Return date"
            type="date"
            min={form.departureDate || today}
            value={form.returnDate}
            onChange={(event) => updateField("returnDate", event.target.value)}
            disabled={form.tripType === "one-way"}
            className="mt-2 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-base outline-none ring-0 transition focus:border-sky-500 focus:bg-white disabled:cursor-not-allowed disabled:opacity-50"
          />
        </label>

        <label className="block text-sm font-medium text-slate-700">
          Passengers
          <select
            aria-label="Passengers"
            value={form.passengers}
            onChange={(event) => updateField("passengers", Number(event.target.value))}
            className="mt-2 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-base outline-none transition focus:border-sky-500 focus:bg-white"
          >
            {[1, 2, 3, 4, 5, 6, 7, 8, 9].map((count) => (
              <option key={count} value={count}>
                {count}
              </option>
            ))}
          </select>
        </label>
      </div>

      {error ? <p className="mt-4 text-sm font-medium text-rose-600">{error}</p> : null}

      <div className="mt-5 flex justify-end">
        <button
          type="submit"
          className="inline-flex items-center justify-center rounded-xl bg-sky-600 px-6 py-3 text-sm font-semibold text-white transition hover:bg-sky-700 focus:outline-none focus:ring-4 focus:ring-sky-200"
        >
          Search flights
        </button>
      </div>
    </form>
  );
}
