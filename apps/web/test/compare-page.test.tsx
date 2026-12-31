import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ROUTES } from "../src/app/routes";
import { usePreferences } from "../src/ui/preferences";
import { serveRealVariants } from "./real-content";
import { serveStaticRoot } from "./static-root";

async function openPage(path: string) {
  serveStaticRoot(await serveRealVariants("4g/4a", "5g/4a", "5g/1b"));
  const router = createMemoryRouter(ROUTES, { initialEntries: [path] });
  render(<RouterProvider router={router} />);
  await screen.findByRole("heading", { level: 1 });
  return router;
}

function listSides() {
  return [...document.querySelectorAll<HTMLElement>("[data-side]")].map(
    (item) => item.dataset.side,
  );
}

function getLink(key: string) {
  const link = document.querySelector<SVGElement>(`[data-step="${key}"] a`);
  if (!link) {
    throw new Error(`no step ${key}`);
  }
  return link;
}

function listSelected() {
  return [
    ...document.querySelectorAll<SVGElement>(".diagram-step[data-selected]"),
  ].map((item) => item.dataset.step);
}

beforeEach(() => {
  usePreferences.setState(usePreferences.getInitialState(), true);
});

describe("Comparison", () => {
  it.each(["/c/4g/4a", "/c/5g/4a"])(
    "given %s, then 4G is at the left and 5GS at the right",
    async (path) => {
      await openPage(path);

      await waitFor(() => {
        expect(listSides()).toEqual(["4g", "5g"]);
      });
    },
  );

  it("given a step, when it is chosen, then its counterpart is marked and the popup leads there", async () => {
    const router = await openPage("/c/4g/4a");
    await waitFor(() => getLink("4g/4a/main/s6"));

    await userEvent.click(getLink("4g/4a/main/s6"));

    expect(listSelected()).toEqual(["4g/4a/main/s6", "5g/4a/main/s7"]);
    const popup = await screen.findByRole("dialog");
    await userEvent.click(
      within(popup).getByRole("link", { name: "Bước tương ứng ở 5GS: 7" }),
    );

    expect(within(popup).getByRole("heading", { level: 3 })).toHaveTextContent(
      /^7 /,
    );
    // After the switch, the same link leads back and keeps the focus.
    expect(
      within(popup).getByRole("link", { name: "Bước tương ứng ở 4G: 6" }),
    ).toHaveFocus();
    expect(router.state.location.pathname).toBe("/c/5g/4a");
    expect(new URLSearchParams(router.state.location.search).get("step")).toBe(
      "5g/4a/main/s7",
    );
    expect(listSelected()).toEqual(["4g/4a/main/s6", "5g/4a/main/s7"]);
  });

  it("given the keyboard, then the arrows stay on a side or cross to the other", async () => {
    await openPage("/c/4g/4a");
    await waitFor(() => getLink("5g/4a/main/s9"));
    getLink("5g/4a/main/s9").focus();

    await userEvent.keyboard("{ArrowDown}");
    await waitFor(() => {
      expect(getLink("5g/4a/main/s10")).toHaveFocus();
    });
    await userEvent.keyboard("{ArrowLeft}");
    await waitFor(() => {
      expect(getLink("4g/4a/main/s8")).toHaveFocus();
    });
    await userEvent.keyboard("{ArrowDown}");
    await waitFor(() => {
      expect(getLink("4g/4a/main/s9")).toHaveFocus();
    });
    await userEvent.keyboard("{Escape}");
    await waitFor(() => {
      expect(listSelected()).toEqual([]);
    });
  });

  it("given a step without a counterpart, then only it is marked", async () => {
    await openPage("/c/4g/4a?step=5g/4a/main/s8");

    await waitFor(() => {
      expect(listSelected()).toEqual(["5g/4a/main/s8"]);
    });
    expect(screen.queryByRole("link", { name: /^Bước tương ứng/ })).toBeNull();
  });

  it("given a title of a phase, when it is used, then only its side folds", async () => {
    await openPage("/c/4g/4a");
    await waitFor(() => getLink("4g/4a/main/s1"));
    const count = document.querySelectorAll('[data-step^="5g/"]').length;
    const phase = document.querySelector('[data-phase^="4g/"]');
    if (!phase) {
      throw new Error("no phase");
    }

    await userEvent.click(phase);

    expect(document.querySelector('[data-step="4g/4a/main/s1"]')).toBeNull();
    expect(document.querySelectorAll('[data-step^="5g/"]')).toHaveLength(count);
  });

  it("given a narrow window, then one side shows and the switch keeps the step", async () => {
    const matchMedia = window.matchMedia.bind(window);
    vi.spyOn(window, "matchMedia").mockImplementation((query) =>
      Object.assign(matchMedia(query), { matches: true }),
    );
    const router = await openPage("/c/4g/4a?step=4g/4a/main/s6");
    await waitFor(() => {
      expect(listSides()).toEqual(["4g"]);
    });

    await userEvent.click(screen.getByRole("button", { name: "5GS" }));

    expect(listSides()).toEqual(["5g"]);
    expect(router.state.location.pathname).toBe("/c/5g/4a");
    expect(listSelected()).toEqual(["5g/4a/main/s7"]);
    vi.restoreAllMocks();
  });

  it("given a variant without a counterpart, then the page tells it", async () => {
    await openPage("/c/5g/1b");

    expect(screen.getByText(/không có biến thể tương ứng/)).toBeInTheDocument();
  });
});

describe("The way to the comparison", () => {
  it("given a chosen step, then the link opens the comparison at that step", async () => {
    const router = await openPage("/s/4g/4a/main?step=s6");

    await userEvent.click(
      await screen.findByRole("link", { name: "So sánh với 5GS" }),
    );

    expect(router.state.location.pathname).toBe("/c/4g/4a");
    await waitFor(() => {
      expect(listSelected()).toEqual(["4g/4a/main/s6", "5g/4a/main/s7"]);
    });
  });

  it("given 5g/1b, then there is no link", async () => {
    await openPage("/s/5g/1b/main");

    await waitFor(() => {
      expect(document.querySelector(".diagram")).not.toBeNull();
    });
    expect(screen.queryByRole("link", { name: /^So sánh/ })).toBeNull();
  });
});
