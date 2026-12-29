import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ROUTES } from "../src/app/routes";
import { computeScale } from "../src/scenario/use-zoom";
import type { BuiltVariant } from "../src/schema/built-content-1.gen";
import { usePreferences } from "../src/ui/preferences";
import { makeBindings, makeEvidenceIndex, makePack } from "./evidence";
import { makeDetail } from "./message-detail";
import { readBuiltFile, readContentRev, serveStaticRoot } from "./static-root";

const PACK = "ep-3f9a0c11d2e7-1";
const DETAIL_PATH = `evidence/${PACK}/messages/1532.0.json`;

function servePack(changes: Parameters<typeof serveStaticRoot>[0] = {}) {
  return serveStaticRoot({
    "evidence/index.json": makeEvidenceIndex(PACK, [makePack(PACK)]),
    [`evidence/${PACK}/bindings.json`]: makeBindings(PACK),
    [DETAIL_PATH]: makeDetail("1532.0"),
    ...changes,
  });
}

async function openPage(search = "") {
  const router = createMemoryRouter(ROUTES, {
    initialEntries: [`/s/4g/3a/main${search}`],
  });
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

function getStepLink(id: string) {
  const link = document.querySelector<SVGElement | HTMLElement>(
    `[data-step=${id}] a, a[data-step=${id}]`,
  );
  if (!link) {
    throw new Error(`no link for the step ${id}`);
  }
  return link;
}

beforeEach(() => {
  usePreferences.setState(usePreferences.getInitialState(), true);
});

describe("Keys of the steps", () => {
  it("given the diagram, when the arrows are used, then the step moves", async () => {
    servePack();
    const { router, diagram } = await openPage();
    diagram.focus();

    await userEvent.keyboard("{ArrowDown}");
    expect(router.state.location.search).toBe("?step=s1");
    expect(getStepLink("s1")).toHaveFocus();
    await userEvent.keyboard("{ArrowDown}");
    expect(router.state.location.search).toBe("?step=s2");
    await screen.findByRole("dialog", { name: /^2 / });
    expect(getStepLink("s2")).toHaveFocus();
    await userEvent.keyboard("{ArrowUp}{ArrowUp}");
    expect(router.state.location.search).toBe("?step=s1");
    await userEvent.keyboard("{End}");
    expect(router.state.location.search).not.toBe("?step=s1");
    await userEvent.keyboard("{Home}");
    expect(router.state.location.search).toBe("?step=s1");
  });

  it("given an open popup, when Enter is used, then it gets the focus", async () => {
    servePack();
    const { router, diagram } = await openPage("?step=s1");
    diagram.focus();
    await userEvent.keyboard("{ArrowDown}");
    const title = await screen.findByRole("heading", { level: 3, name: /^2 / });

    await userEvent.keyboard("{Enter}");
    expect(title).toHaveFocus();

    await userEvent.keyboard("{ArrowDown}");
    expect(router.state.location.search).toBe("?step=s3");
    expect(getStepLink("s3")).toHaveFocus();
  });

  it("given Escape, then the popup closes and the step has the focus", async () => {
    servePack();
    const { router } = await openPage("?step=s2");
    await screen.findByRole("dialog");

    await userEvent.keyboard("{Escape}");

    expect(router.state.location.search).toBe("");
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(getStepLink("s2")).toHaveFocus();
  });

  it("given a hidden step, when the arrows are used, then they pass it", async () => {
    servePack();
    const { router, diagram } = await openPage("?step=s1");
    await userEvent.click(screen.getByRole("checkbox", { name: "eNB" }));
    await userEvent.click(screen.getByRole("checkbox", { name: "MME" }));
    expect(document.querySelector("[data-step=s2]")).toBeNull();
    diagram.focus();

    await userEvent.keyboard("{ArrowDown}");

    const id = router.state.location.search.replace("?step=", "");
    expect(id).not.toBe("s2");
    expect(getStepLink(id)).toHaveFocus();
  });

  it("given the key L, then the list opens and keeps the focus", async () => {
    servePack();
    const { router, diagram } = await openPage("?step=s1");
    diagram.focus();

    await userEvent.keyboard("l");
    expect(screen.getByRole("button", { name: "Danh sách" })).toHaveAttribute(
      "aria-pressed",
      "true",
    );
    expect(getStepLink("s1")).toHaveFocus();
    await userEvent.keyboard("{ArrowDown}");
    expect(router.state.location.search).toBe("?step=s2");

    await userEvent.keyboard("l");
    expect(document.querySelector(".diagram")).not.toBeNull();
    expect(getStepLink("s2")).toHaveFocus();
  });

  it("given a key with Ctrl, then the browser keeps it", async () => {
    servePack();
    const { router, diagram } = await openPage();
    diagram.focus();

    await userEvent.keyboard("{Control>}{ArrowDown}l{/Control}");

    expect(router.state.location.search).toBe("");
    expect(document.querySelector(".diagram")).not.toBeNull();
  });

  it("given two screens, when an arrow is used, then the other opens", async () => {
    const path = `scenario/${await readContentRev()}/4g/3a.json`;
    const variant = (await readBuiltFile(path)) as BuiltVariant;
    const [first] = variant.screens;
    if (!first) {
      throw new Error("the example has no screen");
    }
    variant.screens.push({ ...first, key: "second", title: { vi: "Hai" } });
    servePack({ [path]: variant });
    const { router, diagram } = await openPage("?step=s1");
    diagram.focus();

    await userEvent.keyboard("{ArrowRight}");

    expect(router.state.location.pathname).toBe("/s/4g/3a/second");
    expect(router.state.location.search).toBe("");
    const second = await screen.findByRole("group", { name: "Hai" });
    await waitFor(() => {
      expect(second).toHaveFocus();
    });
    await userEvent.keyboard("{ArrowLeft}");
    expect(router.state.location.pathname).toBe("/s/4g/3a/main");
  });
});

describe("Zoom", () => {
  const DRAWING = { width: 1000, height: 2000 };
  const BOX = { width: 500, height: 400 };

  it.each([
    ["width", 0.5],
    ["screen", 0.2],
    [1.5, 1.5],
    [100, 4],
  ] as const)("given %s, then the scale is %d", (zoom, scale) => {
    expect(computeScale(zoom, DRAWING, BOX)).toBe(scale);
  });

  it("given the zoom keys, then only the size of the drawing changes", async () => {
    servePack();
    const { diagram } = await openPage();
    const body = document.querySelector(".diagram-body");
    const viewBox = body?.getAttribute("viewBox");
    const width = Number(body?.getAttribute("width"));
    diagram.focus();

    await userEvent.keyboard("+");
    expect(Number(body?.getAttribute("width"))).toBeCloseTo(width * 1.25);
    await userEvent.keyboard("--");
    expect(Number(body?.getAttribute("width"))).toBeCloseTo(width / 1.25);
    await userEvent.keyboard("0");
    expect(Number(body?.getAttribute("width"))).toBeCloseTo(600);
    expect(body?.getAttribute("viewBox")).toBe(viewBox);
    expect(
      screen.getByRole("button", { name: "Vừa bề ngang" }),
    ).toHaveAttribute("aria-pressed", "true");
  });

  it("given the wheel, then only Ctrl makes it zoom", async () => {
    servePack();
    const { diagram } = await openPage();
    const body = document.querySelector(".diagram-body");
    const width = Number(body?.getAttribute("width"));

    // `fireEvent` returns false when the page stops the browser's own action.
    expect(fireEvent.wheel(diagram, { deltaY: -100 })).toBe(true);
    expect(Number(body?.getAttribute("width"))).toBe(width);
    expect(fireEvent.wheel(diagram, { deltaY: -100, ctrlKey: true })).toBe(
      false,
    );
    expect(Number(body?.getAttribute("width"))).toBeGreaterThan(width);
  });
});

describe("Preload", () => {
  function countReads(server: ReturnType<typeof servePack>) {
    return server.listPaths().filter((path) => path.endsWith(DETAIL_PATH))
      .length;
  }

  it("given a pointer that rests on a step, then its files are read once", async () => {
    const server = servePack();
    await openPage();
    expect(countReads(server)).toBe(0);

    await userEvent.hover(getStepLink("s2"));
    await vi.waitFor(() => {
      expect(countReads(server)).toBe(1);
    });
    expect(screen.queryByRole("dialog")).toBeNull();

    await userEvent.click(getStepLink("s2"));
    await screen.findByRole("tree");
    expect(countReads(server)).toBe(1);
  });

  it("given a pointer that only crosses a step, then nothing is read", async () => {
    const server = servePack();
    const { diagram } = await openPage();

    fireEvent.pointerOver(getStepLink("s2"));
    fireEvent.pointerOver(diagram);
    await new Promise((resolve) => setTimeout(resolve, 200));

    expect(countReads(server)).toBe(0);
  });

  it("given a step that gets the focus, then its files are read", async () => {
    const server = servePack();
    await openPage();

    getStepLink("s2").focus();

    await vi.waitFor(() => {
      expect(countReads(server)).toBe(1);
    });
  });
});
