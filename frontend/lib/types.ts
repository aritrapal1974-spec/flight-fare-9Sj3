export type SortOption =
  | "price_inr_asc"
  | "price_inr_desc"
  | "duration_asc"
  | "duration_desc";

export interface Flight {
  id: number;
  airline: string;
  flight_number?: string | null;
  origin: string;
  destination: string;
  departure_date?: string | null;
  departure_time?: string | null;
  arrival_time?: string | null;
  duration?: string | null;
  stops: number;
  price: number;
  currency: string;
  price_inr?: number | null;
  exchange_rate?: number | null;
  source: string;
  scraped_at?: string | null;
}

export interface SearchParams {
  origin: string;
  destination: string;
  departureDate: string;
  returnDate?: string;
  passengers: number;
}

export interface SearchResponse {
  success: boolean;
  count: number;
  origin: string;
  destination: string;
  departure_date: string;
  return_date?: string | null;
  passengers: number;
  flights: Flight[];
}

export interface FlightListResponse {
  success: boolean;
  count: number;
  page: number;
  limit: number;
  total: number;
  total_pages: number;
  flights: Flight[];
}

export interface FlightFiltersState {
  maxPrice: number | null;
  stops: string[];
  airline: string[];
}
