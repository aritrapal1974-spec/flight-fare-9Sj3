import Link from "next/link";
import { Flight } from "@/lib/types";
import { formatPrice, getStopsLabel } from "@/lib/flight-utils";

interface FlightCardProps {
  flight: Flight;
  route: { origin: string; destination: string; departureDate?: string };
}

export function FlightCard({ flight, route }: FlightCardProps) {
  const priceDisplay = formatPrice(flight.price_inr ?? flight.price, "INR");
  const originalPrice = flight.price
    ? `${flight.currency || "USD"} ${new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 }).format(flight.price)}`
    : "N/A";

  return (
    <article className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-sky-200 hover:shadow-md md:p-5">
      <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
        <div>
          <div className="flex items-center justify-between gap-3">
            <div>
              <p className="text-lg font-semibold text-slate-900">{flight.airline}</p>
              <p className="text-sm text-slate-500">{flight.flight_number || "Flight"}</p>
            </div>
            <div className="text-right">
              <p className="text-2xl font-bold text-sky-700">{priceDisplay}</p>
              <p className="text-xs text-slate-500">{originalPrice}</p>
            </div>
          </div>

          <div className="mt-5 flex items-center gap-4 text-sm text-slate-600">
            <span className="font-semibold text-slate-900">{flight.departure_time || "--:--"}</span>
            <span>{route.origin}</span>
            <div className="h-px flex-1 bg-slate-200" />
            <span className="text-slate-500">{flight.duration || "N/A"}</span>
            <div className="h-px flex-1 bg-slate-200" />
            <span className="font-semibold text-slate-900">{flight.arrival_time || "--:--"}</span>
            <span>{route.destination}</span>
          </div>

          <div className="mt-3 flex flex-wrap items-center gap-3 text-sm text-slate-600">
            <span>{getStopsLabel(flight.stops)}</span>
            <span className="text-slate-300">•</span>
            <span>{flight.source}</span>
          </div>
        </div>

        <div className="flex items-center justify-end md:flex-col md:items-end">
          <Link
            href={`/flights/${flight.id}?origin=${route.origin}&destination=${route.destination}&departureDate=${route.departureDate || ""}`}
            className="inline-flex items-center justify-center rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium text-slate-700 transition hover:border-sky-500 hover:text-sky-700"
          >
            View details
          </Link>
        </div>
      </div>
    </article>
  );
}
