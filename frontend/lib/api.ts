import { FlightListResponse, SearchParams, SearchResponse } from "@/lib/types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://127.0.0.1:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      Accept: "application/json",
      ...(init?.headers ?? {}),
    },
  });

  if (!response.ok) {
    const errorText = await response.text();
    let message = "We couldn't retrieve flights right now. Please try again.";

    try {
      const parsed = JSON.parse(errorText) as { detail?: string; error?: string; message?: string };
      if (parsed.detail) {
        message = parsed.detail;
      } else if (parsed.error) {
        message = parsed.error;
      } else if (parsed.message) {
        message = parsed.message;
      }
    } catch {
      // Ignore malformed JSON and fall back to the default message.
    }

    throw new Error(message);
  }

  return response.json() as Promise<T>;
}

export async function checkHealth() {
  return request<{ status: string; database: string; environment: string }>("/health");
}

export async function searchFlights(params: SearchParams): Promise<SearchResponse> {
  const searchParams = new URLSearchParams({
    origin: params.origin,
    destination: params.destination,
    departure_date: params.departureDate,
    passengers: String(params.passengers),
  });

  if (params.returnDate) {
    searchParams.set("return_date", params.returnDate);
  }

  return request<SearchResponse>(`/api/scraper/search?${searchParams.toString()}`);
}

export async function getSavedFlights(params: {
  origin?: string;
  destination?: string;
  departure_date?: string;
  max_price_inr?: number;
  max_stops?: number;
  sort?: string;
  page?: number;
  limit?: number;
}): Promise<FlightListResponse> {
  const query = new URLSearchParams();

  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      query.set(key, String(value));
    }
  });

  return request<FlightListResponse>(`/api/flights/?${query.toString()}`);
}
