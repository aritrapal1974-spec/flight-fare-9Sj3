import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { FlightSearchForm } from "@/components/search/FlightSearchForm";

jest.mock("next/navigation", () => ({
  useRouter: () => ({
    push: jest.fn(),
  }),
}));

describe("FlightSearchForm", () => {
  it("renders the search form", () => {
    render(<FlightSearchForm />);

    expect(screen.getByLabelText(/from airport/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/to airport/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/departure date/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /search flights/i })).toBeInTheDocument();
  });

  it("validates required fields before submitting", async () => {
    const user = userEvent.setup();
    render(<FlightSearchForm />);

    const destination = screen.getByLabelText(/to airport/i);
    const departure = screen.getByLabelText(/departure date/i);

    await user.clear(screen.getByLabelText(/from airport/i));
    await user.type(destination, "BOM");
    await user.clear(departure);

    await user.click(screen.getByRole("button", { name: /search flights/i }));

    expect(screen.getByText(/please enter both origin and destination airports/i)).toBeInTheDocument();
  });
});
