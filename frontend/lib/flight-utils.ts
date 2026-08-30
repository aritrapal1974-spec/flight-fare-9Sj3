import { Flight, FlightFiltersState, SortOption } from "@/lib/types";

export function formatPrice(value?: number | null, currency = "INR") {
  const numeric = typeof value === "number" ? value : Number(value ?? 0);
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency,
    maximumFractionDigits: 0,
  }).format(numeric);
}

export function formatDuration(duration?: string | null) {
  if (!duration) return "N/A";
  return duration;
}

export function getStopsLabel(stops: number) {
  if (stops === 0) return "Non-stop";
  if (stops === 1) return "1 stop";
  return `${stops}+ stops`;
}

export function filterFlights(flights: Flight[], filters: FlightFiltersState) {
  return flights.filter((flight) => {
    const maxPrice = filters.maxPrice;
    const flightPrice = flight.price_inr ?? flight.price;

    if (maxPrice !== null && typeof maxPrice === "number" && flightPrice > maxPrice) {
      return false;
    }

    if (filters.stops.length > 0 && !filters.stops.includes(String(flight.stops))) {
      return false;
    }

    if (filters.airline.length > 0 && !filters.airline.includes(flight.airline)) {
      return false;
    }

    return true;
  });
}

export function sortFlights(flights: Flight[], sortKey: SortOption) {
  const list = [...flights];

  switch (sortKey) {
    case "price_inr_asc":
      return list.sort((a, b) => Number(a.price_inr ?? a.price) - Number(b.price_inr ?? b.price));
    case "price_inr_desc":
      return list.sort((a, b) => Number(b.price_inr ?? b.price) - Number(a.price_inr ?? a.price));
    case "duration_asc":
      return list.sort((a, b) => parseDuration(a.duration ?? "0") - parseDuration(b.duration ?? "0"));
    case "duration_desc":
      return list.sort((a, b) => parseDuration(b.duration ?? "0") - parseDuration(a.duration ?? "0"));
    default:
      return list;
  }
}

function parseDuration(duration: string) {
  const match = duration.match(/(\d+)h\s*(\d+)?m?/i);
  if (!match) return 0;
  const hours = Number(match[1] ?? 0);
  const minutes = Number(match[2] ?? 0);
  return hours * 60 + minutes;
}
