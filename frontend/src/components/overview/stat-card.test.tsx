import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Activity } from "lucide-react";
import { StatCard } from "./stat-card";

describe("StatCard", () => {
  it("renders the measured label, value, and change", () => {
    render(<StatCard label="Requests" value="42" change="0.0% errors" icon={Activity} />);
    expect(screen.getByText("Requests")).toBeInTheDocument();
    expect(screen.getByText("42")).toBeInTheDocument();
    expect(screen.getByText("0.0% errors")).toBeInTheDocument();
  });
});
