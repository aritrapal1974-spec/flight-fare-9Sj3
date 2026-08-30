import { render, screen } from "@testing-library/react";
import { FlightCard } from "@/components/flights/FlightCard";
import { Flight } from "@/lib/types";

describe("FlightCard", () => {
  const flight: Flight = {
    id: 42,
    airline: "IndiGo",
    flight_number: "6E 6348",
    origin: "MAA",
    destination: "BOM",
    departure_date: "2026-09-24",
    departure_time: "09:00",
    arrival_time: "10:50",
    duration: "1h 50m",
    stops: 0,
    price: 78,
    currency: "USD",
    price_inr: 7440,
    exchange_rate: 95.38,
    source: "Ignav",
    scraped_at: "2026-08-30T00:00:00Z",
  };

  it("renders flight data and INR highlight", () => {
    render(<FlightCard flight={flight} route={{ origin: "MAA", destination: "BOM", departureDate: "2026-09-24" }} />);

    expect(screen.getByText("IndiGo")).toBeInTheDocument();
    expect(screen.getByText("6E 6348")).toBeInTheDocument();
    expect(screen.getByText("₹7,440")).toBeInTheDocument();
    expect(screen.getByText("USD 78")).toBeInTheDocument();
  });
});
