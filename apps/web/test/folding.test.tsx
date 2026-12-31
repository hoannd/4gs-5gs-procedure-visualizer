import {
  act,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it } from "vitest";

import { ROUTES } from "../src/app/routes";
import type { BuiltVariant } from "../src/schema/built-content-1.gen";
import { computeMoments } from "../src/scenario/screen-bands";
import { usePreferences } from "../src/ui/preferences";
import { makeBindings, makeEvidenceIndex, makePack } from "./evidence";
import { makeDetail } from "./message-detail";
import { readBuiltFile, readContentRev, serveStaticRoot } from "./static-root";

const PACK = "ep-3f9a0c11d2e7-1";

async function readVariant(): Promise<[string, BuiltVariant]> {
  const path = `scenario/${await readContentRev()}/4g/3a.json`;
  return [path, (await readBuiltFile(path)) as BuiltVariant];
}

/** The steps of 4g/3a on two screens: s1 to s4, and s5 to s9. */
function splitScreens(variant: BuiltVariant): BuiltVariant {
  const [first] = variant.screens;
  if (!first) {
    throw new Error("the example has no screen");
  }
  const makeScreen = (key: string, steps: typeof first.steps) => ({
    ...first,
    key,
    title: { vi: key },
    phases: [],
    steps,
  });
  return {
    ...variant,
    screens: [
      makeScreen("main", first.steps.slice(0, 4)),
      makeScreen("second", first.steps.slice(4)),
    ],
  };
}

async function openPage(
  path = "/s/4g/3a/main",
  changes: Parameters<typeof serveStaticRoot>[0] = {},
) {
  serveStaticRoot({
    "evidence/index.json": makeEvidenceIndex(PACK, [makePack(PACK)]),
    [`evidence/${PACK}/bindings.json`]: makeBindings(PACK),
    [`evidence/${PACK}/messages/1532.0.json`]: makeDetail("1532.0"),
    ...changes,
  });
  const router = createMemoryRouter(ROUTES, { initialEntries: [path] });
  render(<RouterProvider router={router} />);
  const diagram = await waitFor(() => {
    const element = document.querySelector<HTMLElement>(".diagram");
    if (!element) {
      throw new Error("the page has no diagram");
    }
    return element;
  });
  return { router, diagram };
}

function findStep(id: string) {
  return document.querySelector(`[data-step=${id}]`);
}

function getPhases() {
  return [...document.querySelectorAll<SVGElement>("[data-phase]")];
}

function getBand(key: string) {
  return document.querySelector(`[data-band=${key}]`)?.textContent;
}

function getSearch() {
  return screen.getByRole("searchbox", { name: "Tìm bước" });
}

beforeEach(() => {
  usePreferences.setState(usePreferences.getInitialState(), true);
});

describe("Phases", () => {
  it("given a title, when it is used, then its steps fold and come back", async () => {
    await openPage();
    const [phase] = getPhases();
    if (!phase) {
      throw new Error("the screen has no phase");
    }
    const count = document.querySelectorAll("[data-step]").length;

    await userEvent.click(phase);

    expect(findStep("s1")).toBeNull();
    expect(phase).toHaveAttribute("aria-expanded", "false");
    expect(phase).toHaveAccessibleName(/\d bước, Có gói: 1/);
    phase.focus();
    await userEvent.keyboard("{Enter}");
    expect(document.querySelectorAll("[data-step]")).toHaveLength(count);
  });

  it("given the key P, then the phase of the step folds and keeps the focus", async () => {
    const { diagram } = await openPage("/s/4g/3a/main?step=s1");
    diagram.focus();

    await userEvent.keyboard("p");
    expect(findStep("s1")).toBeNull();
    expect(getPhases()[0]).toHaveFocus();

    await userEvent.keyboard("p");
    expect(findStep("s1")?.querySelector("a")).toHaveFocus();
  });

  it("given a folded phase, when a link names its step, then it opens", async () => {
    const { router } = await openPage("/s/4g/3a/main?step=s1");
    await userEvent.click(
      screen.getByRole("button", { name: "Gập hết phase" }),
    );
    expect(document.querySelectorAll("[data-step]")).toHaveLength(0);

    await act(() => router.navigate("/s/4g/3a/main"));
    expect(findStep("s1")).toBeNull();
    await act(() => router.navigate("/s/4g/3a/main?step=s1"));

    expect(findStep("s1")).not.toBeNull();
    // The phase stays open when the person goes on.
    await act(() => router.navigate("/s/4g/3a/main"));
    expect(findStep("s1")).not.toBeNull();
  });

  it("given folded phases, when the arrow is used, then it passes them", async () => {
    const { router } = await openPage();
    const [first, second] = getPhases();
    if (!first || !second) {
      throw new Error("the screen needs two phases");
    }
    await userEvent.click(first);
    first.focus();

    await userEvent.keyboard("{ArrowDown}");

    const id = router.state.location.search.replace("?step=", "");
    expect(findStep(id)).not.toBeNull();
    expect(document.querySelector("[data-step]")).toBe(findStep(id));
  });
});

describe("Groups", () => {
  it("given a group, when it folds, then one column has its lifelines", async () => {
    await openPage();
    expect(document.querySelectorAll("[data-lifeline]")).toHaveLength(5);

    await userEvent.click(screen.getByRole("checkbox", { name: "EPC" }));
    expect(document.querySelectorAll("[data-lifeline]")).toHaveLength(3);
    expect(document.querySelector("[data-hidden-from]")).not.toBeNull();

    await userEvent.click(screen.getByRole("button", { name: "Hiện tất cả" }));
    expect(document.querySelectorAll("[data-lifeline]")).toHaveLength(5);
  });
});

describe("Bands", () => {
  it("given two screens, then each has its state at both ends", async () => {
    const [path, variant] = await readVariant();
    const changes = { [path]: splitScreens(variant) };
    const { router } = await openPage("/s/4g/3a/main", changes);

    expect(getBand("enter")).toMatch(/^Trước procedure.*Connected/);
    expect(getBand("leave")).toMatch(/^Khi rời màn hình này.*Connected/);
    expect(getBand("leave")).toContain("S1 bearer: đã thiết lập");

    await act(() => router.navigate("/s/4g/3a/second"));
    await waitFor(() => {
      expect(getBand("enter")).toMatch(/^Khi vào màn hình này.*Connected/);
    });
    expect(getBand("leave")).toMatch(/^Sau procedure.*Idle/);
    expect(getBand("leave")).toContain("S1 bearer: đã giải phóng");

    await userEvent.click(screen.getByRole("button", { name: "Danh sách" }));
    expect(screen.getByText("Sau procedure").parentElement).toHaveTextContent(
      "S1 bearer: đã giải phóng",
    );
  });

  it("given the last screen, then the end is `after` of the variant", async () => {
    const [, variant] = await readVariant();
    const split = splitScreens(variant);
    const first = computeMoments(split, "main");
    const second = computeMoments(split, "second");

    expect(first.enter.state).toEqual(variant.before);
    expect(second.enter).toEqual(first.leave);
    expect(second.leave.state).toEqual(variant.after);
    expect(
      Object.fromEntries(
        second.leave.tunnels.map((item) => [item.name, item.state]),
      ),
    ).toEqual(variant.tunnels?.after);
  });

  it("given a tunnel that is modified first, then its old ends are unknown", async () => {
    const [, variant] = await readVariant();
    for (const step of variant.screens.flatMap((item) => item.steps)) {
      if (step.kind === "tunnel") {
        step.event = "modified";
      }
    }

    const { enter, leave } = computeMoments(variant, "main");

    expect(enter.tunnels[0]?.between).toBeNull();
    expect(leave.tunnels[0]).toMatchObject({
      state: "established",
      between: ["enb", "sgw"],
    });
  });
});

describe("Search", () => {
  it("given the key /, when a text is found, then Enter goes through it", async () => {
    const { router, diagram } = await openPage();
    diagram.focus();
    await userEvent.keyboard("/");
    expect(getSearch()).toHaveFocus();

    await userEvent.keyboard("context release");
    const found = [
      ...document.querySelectorAll<SVGElement>(".diagram-step[data-found]"),
    ].map((item) => item.dataset.step);
    expect(found.length).toBeGreaterThan(1);
    expect(screen.getByText(`${String(found.length)} bước khớp`)).toBeVisible();

    for (const id of [...found, found[0]]) {
      await userEvent.keyboard("{Enter}");
      expect(router.state.location.search).toBe(`?step=${id ?? ""}`);
      expect(getSearch()).toHaveFocus();
    }
    await userEvent.keyboard("{Shift>}{Enter}{/Shift}");
    expect(router.state.location.search).toBe(`?step=${found.at(-1) ?? ""}`);

    await userEvent.keyboard("{Escape}");
    expect(getSearch()).toHaveValue("");
    await userEvent.keyboard("{Escape}");
    expect(findStep(found.at(-1) ?? "")?.querySelector("a")).toHaveFocus();
  });

  it("given a number, then only that step is found, also in a fold", async () => {
    await openPage();
    await userEvent.click(
      screen.getByRole("button", { name: "Gập hết phase" }),
    );

    await userEvent.type(getSearch(), "2");
    expect(screen.getByText("1 bước khớp")).toBeVisible();
    expect(document.querySelectorAll("[data-phase][data-found]")).toHaveLength(
      1,
    );
    await userEvent.keyboard("{Enter}");

    expect(findStep("s2")).toHaveAttribute("data-found");
  });

  it("given an IE and no accents, then its step is found", async () => {
    await openPage();

    await userEvent.type(getSearch(), "CAUSE");
    expect(findStep("s2")).toHaveAttribute("data-found");
    await userEvent.clear(getSearch());
    await userEvent.type(getSearch(), "giai phong");
    expect(document.querySelector("[data-found]")).not.toBeNull();
  });
});

describe("Filters", () => {
  function listPale() {
    return [...document.querySelectorAll<SVGElement>("[data-dimmed]")].map(
      (item) => item.dataset.step,
    );
  }

  it("given a filter, then the other steps are pale but stay", async () => {
    await openPage();
    const count = document.querySelectorAll("[data-step]").length;

    await userEvent.click(
      screen.getByRole("checkbox", { name: "Chỉ bước có gói" }),
    );
    expect(listPale()).toHaveLength(count - 2);
    expect(listPale()).not.toContain("s2");
    expect(listPale()).not.toContain("s6");

    await userEvent.selectOptions(
      screen.getByRole("combobox", { name: "Trên giao diện" }),
      "S11",
    );
    expect(listPale()).toHaveLength(count);
    await userEvent.click(
      screen.getByRole("checkbox", { name: "Chỉ bước có gói" }),
    );
    expect(listPale()).toHaveLength(count - 2);
    expect(document.querySelectorAll("[data-step]")).toHaveLength(count);
  });

  it("given a lifeline, then the steps that touch it stay clear", async () => {
    await openPage();

    await userEvent.selectOptions(
      screen.getByRole("combobox", { name: "Chạm lifeline" }),
      "UE",
    );

    expect(listPale()).toContain("s3");
    expect(listPale()).not.toContain("s7");
  });
});

describe("Hint at the pointer", () => {
  it("given an arrow, then its ends and its words show", async () => {
    const { diagram } = await openPage();
    const link = findStep("s2")?.querySelector("a");
    if (!link) {
      throw new Error("s2 has no link");
    }

    fireEvent.pointerOver(link);

    const hint = document.querySelector(".step-hint");
    expect(hint).toHaveTextContent(/^2 UE Context Release Request/);
    expect(hint).toHaveTextContent(/eNB → MME · S1-MME.*Có gói/);
    expect(
      [
        ...document.querySelectorAll<SVGElement>(
          "[data-lifeline][data-highlighted]",
        ),
      ].map((item) => item.dataset.lifeline),
    ).toEqual(["enb", "mme"]);

    fireEvent.pointerOver(diagram);
    expect(document.querySelector(".step-hint")).toBeNull();
  });
});
