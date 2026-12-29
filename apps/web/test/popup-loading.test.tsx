import { fireEvent, render, screen } from "@testing-library/react";
import { createMemoryRouter, RouterProvider } from "react-router";
import { expect, it, vi } from "vitest";

import { ROUTES } from "../src/app/routes";
import { serveStaticRoot } from "./static-root";

// This test has its own file: the popup module must be new when it starts.
it("given a page with its steps, when the first message is chosen, then no loading line comes first", async () => {
  serveStaticRoot();
  const router = createMemoryRouter(ROUTES, {
    initialEntries: ["/s/4g/3a/main"],
  });
  render(<RouterProvider router={router} />);
  const step = await screen.findByRole("link", { name: /^2/ });
  // The popup is ready soon after the steps, before a person clicks.
  await vi.dynamicImportSettled();
  await new Promise((resolve) => setTimeout(resolve, 0));

  fireEvent.click(step);

  expect(screen.getByRole("dialog")).toBeVisible();
});
