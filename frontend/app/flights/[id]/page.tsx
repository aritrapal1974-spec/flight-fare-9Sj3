import { notFound } from "next/navigation";
import { getSavedFlights } from "@/lib/api";
import { formatPrice } from "@/lib/flight-utils";

export default async function FlightDetailPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: Promise<{ origin?: string; destination?: string; departureDate?: string }>;
}) {
  const { id } = await params;
  const { origin, destination, departureDate } = await searchParams;

  const response = await getSavedFlights({
    origin: origin || undefined,
    destination: destination || undefined,
    departure_date: departureDate || undefined,
    page: 1,
    limit: 100,
  });

  const flight = response.flights.find((item) => String(item.id) === id);

  if (!flight) {
    notFound();
  }

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-8 md:px-6 lg:px-8">
      <div className="mx-auto max-w-4xl rounded-3xl border border-slate-200 bg-white p-6 shadow-sm md:p-8">
        <div className="flex flex-col gap-4 border-b border-slate-200 pb-6 md:flex-row md:items-end md:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.2em] text-sky-600">Flight details</p>
            <h1 className="mt-2 text-3xl font-bold text-slate-900">{flight.airline}</h1>
            <p className="mt-1 text-slate-500">{flight.flight_number || "Flight"}</p>
          </div>
          <div className="text-left md:text-right">
            <p className="text-sm text-slate-500">Current fare</p>
            <p className="text-3xl font-bold text-sky-700">
              {formatPrice(flight.price_inr ?? flight.price, "INR")}
            </p>
            <p className="text-sm text-slate-500">
              {flight.currency} {flight.price ?? "--"}
            </p>
          </div>
        </div>

        <div className="mt-6 grid gap-5 md:grid-cols-2">
          <div className="rounded-2xl bg-slate-50 p-4">
            <p className="text-sm text-slate-500">Route</p>
            <p className="mt-2 text-lg font-semibold text-slate-900">
              {flight.origin} → {flight.destination}
            </p>
          </div>
          <div className="rounded-2xl bg-slate-50 p-4">
            <p className="text-sm text-slate-500">Departure</p>
            <p className="mt-2 text-lg font-semibold text-slate-900">
              {flight.departure_date} · {flight.departure_time}
            </p>
          </div>
          <div className="rounded-2xl bg-slate-50 p-4">
            <p className="text-sm text-slate-500">Arrival</p>
            <p className="mt-2 text-lg font-semibold text-slate-900">
              {flight.arrival_time}
            </p>
          </div>
          <div className="rounded-2xl bg-slate-50 p-4">
            <p className="text-sm text-slate-500">Duration</p>
            <p className="mt-2 text-lg font-semibold text-slate-900">{flight.duration || "N/A"}</p>
          </div>
          <div className="rounded-2xl bg-slate-50 p-4">
            <p className="text-sm text-slate-500">Stops</p>
            <p className="mt-2 text-lg font-semibold text-slate-900">{flight.stops}</p>
          </div>
          <div className="rounded-2xl bg-slate-50 p-4">
            <p className="text-sm text-slate-500">Source</p>
            <p className="mt-2 text-lg font-semibold text-slate-900">{flight.source}</p>
          </div>
          <div className="rounded-2xl bg-slate-50 p-4">
            <p className="text-sm text-slate-500">Exchange rate</p>
            <p className="mt-2 text-lg font-semibold text-slate-900">{flight.exchange_rate ?? "N/A"}</p>
          </div>
          <div className="rounded-2xl bg-slate-50 p-4">
            <p className="text-sm text-slate-500">Scraped</p>
            <p className="mt-2 text-lg font-semibold text-slate-900">
              {flight.scraped_at ? new Date(flight.scraped_at).toLocaleString() : "N/A"}
            </p>
          </div>
        </div>
      </div>
    </main>
  );
}
