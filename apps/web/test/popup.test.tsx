import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it } from "vitest";

import { ROUTES } from "../src/app/routes";
import type { SpecEntry } from "../src/schema/spec-entry-1.gen";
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

function openPage(search: string) {
  const router = createMemoryRouter(ROUTES, {
    initialEntries: [`/s/4g/3a/main${search}`],
  });
  render(<RouterProvider router={router} />);
  return router;
}

function listRowPaths() {
  return screen.getAllByRole("treeitem").map((row) => row.textContent);
}

function listSelectedBytes() {
  const cells = document.querySelectorAll<HTMLElement>(
    ".hex-digits [data-selected]",
  );
  return [...cells].map((cell) => Number(cell.dataset.offset));
}

beforeEach(() => {
  usePreferences.setState(usePreferences.getInitialState(), true);
});

describe("Popup of a message", () => {
  it("given a step with a packet, when it is chosen, then it has three tabs", async () => {
    servePack();
    openPage("");

    await userEvent.click(await screen.findByRole("link", { name: /^2/ }));

    const popup = await screen.findByRole("dialog", {
      name: "2 UE Context Release Request",
    });
    expect(
      within(popup)
        .getAllByRole("tab")
        .map((tab) => tab.textContent),
    ).toEqual(["Decoded", "Hex", "Spec"]);
    expect(await within(popup).findByRole("tree")).toBeVisible();
    expect(popup).toHaveTextContent("eNB → MME (node trong trace: eNB-A");
    expect(popup).toHaveTextContent("Có gói. Frame 1532");
    expect(popup).toHaveTextContent("+0.0 ms");
    expect(popup).toHaveTextContent("radioNetwork: user-inactivity");
  });

  it("given the tree, then each mark tells its meaning", async () => {
    servePack();
    openPage("?step=s2");
    await screen.findByRole("tree");

    const getRow = (name: RegExp) => screen.getByRole("treeitem", { name });
    const cause = getRow(/Cause$/);
    expect(within(cause).getByRole("img")).toHaveAccessibleName(
      /^IE cần chú ý: /,
    );
    expect(getRow(/Unknown IE/)).toHaveTextContent("?");
    expect(getRow(/Broken IE/)).toHaveTextContent("⚠");
    expect(getRow(/MME-UE-S1AP-ID/)).toHaveTextContent("▨");
  });

  it("given a node, when it is chosen, then its bytes are marked", async () => {
    servePack();
    const router = openPage("?step=s2");

    await userEvent.click(
      await screen.findByRole("treeitem", { name: /user-inactivity/ }),
    );
    expect(router.state.location.search).toBe("?step=s2&ie=0.0.1.0");
    expect(listSelectedBytes()).toEqual([42]);

    await userEvent.click(screen.getByRole("tab", { name: "Hex" }));
    expect(listSelectedBytes()).toEqual([42]);
    expect(
      screen.getByText(/initiatingMessage › Cause › radioNetwork/),
    ).toBeVisible();
  });

  it("given a byte, when it is chosen, then its node is chosen", async () => {
    servePack();
    const router = openPage("?step=s2&tab=hex");
    const view = await screen.findByRole("group", { name: "Byte của message" });

    await userEvent.click(within(view).getByText("2a"));
    expect(router.state.location.search).toContain("ie=0.0.1.0");

    await userEvent.keyboard("{ArrowLeft}");
    expect(router.state.location.search).toMatch(/ie=0\.0\.1$/);
    expect(listSelectedBytes()).toEqual([40, 41, 42, 43]);

    await userEvent.click(screen.getByRole("tab", { name: "Decoded" }));
    expect(screen.getByRole("treeitem", { selected: true })).toHaveTextContent(
      "Cause",
    );
  });

  it("given a node in joined bytes, then the tab Hex shows those", async () => {
    servePack();
    openPage("?step=s2&tab=hex&ie=1");

    expect(await screen.findByLabelText("Khối byte")).toHaveDisplayValue(
      "Joined (3)",
    );
    expect(listSelectedBytes()).toEqual([0, 1, 2]);

    await userEvent.selectOptions(screen.getByLabelText("Khối byte"), "0");
    expect(listSelectedBytes()).toEqual([]);
  });

  it("given the keyboard, then it opens, closes and chooses nodes", async () => {
    servePack();
    const router = openPage("?step=s2");
    const tree = await screen.findByRole("tree");
    tree.focus();

    await userEvent.keyboard("{Home}{ArrowRight}");
    expect(listRowPaths().slice(0, 3)).toEqual([
      "▾Tầng dưới",
      "Frame 1532",
      "SCTP",
    ]);
    await userEvent.keyboard("{ArrowDown}{ArrowDown}{Enter}");
    expect(router.state.location.search).toContain("ie=c.1");
    await userEvent.keyboard("{ArrowLeft}{ArrowLeft}");
    expect(listRowPaths()[0]).toBe("▸Tầng dưới");
    expect(tree).toHaveAttribute(
      "aria-activedescendant",
      screen.getAllByRole("treeitem")[0]?.id,
    );
  });

  it("given a search, then only matches and their parents stay", async () => {
    servePack();
    openPage("?step=s2");

    const popup = within(await screen.findByRole("dialog"));
    await userEvent.type(await popup.findByRole("searchbox"), "sctp");

    expect(listRowPaths()).toEqual(["▾Tầng dưới", "SCTP"]);
    expect(screen.getByText("1 dòng khớp")).toBeVisible();
  });

  it("given 5000 nodes, then the page draws only the visible ones", async () => {
    const children = Array.from({ length: 5000 }, (_, index) => ({
      label: `Node ${String(index)}`,
    }));
    servePack({
      [DETAIL_PATH]: makeDetail("1532.0", {
        tree: [{ label: "Root", children }],
      }),
    });
    openPage("?step=s2");

    await screen.findByRole("tree");
    expect(screen.getAllByRole("treeitem").length).toBeLessThan(60);
  });

  it("given the tab Spec, then it has the entry of the message", async () => {
    servePack();
    const router = openPage("?step=s2");

    await userEvent.click(await screen.findByRole("tab", { name: "Spec" }));

    expect(router.state.location.search).toBe("?step=s2&tab=spec");
    const table = await screen.findByRole("table");
    const rev = await readContentRev();
    const entry = (await readBuiltFile(
      `spec/${rev}/s1ap.UEContextReleaseRequest.json`,
    )) as SpecEntry;
    for (const ie of entry.ies) {
      expect(
        within(table).getByRole("rowheader", {
          name: new RegExp(`${ie.name}$`),
        }),
      ).toBeVisible();
    }
    expect(
      within(table).getByRole("columnheader", { name: "Mã IE" }),
    ).toBeVisible();
    expect(
      within(table).queryByRole("columnheader", { name: "Instance" }),
    ).toBeNull();
  });

  it("given a copy without the IEs, then the tab Spec has a link", async () => {
    servePack({
      "config.json": { static_root: "/static/", spec_details: "reference" },
    });
    openPage("?step=s2&tab=spec");

    const popup = await screen.findByRole("dialog");
    expect(
      await within(popup).findByRole("link", { name: /3GPP/ }),
    ).toHaveAttribute(
      "href",
      "https://www.3gpp.org/ftp/Specs/archive/36_series/36.413/",
    );
    expect(within(popup).getByText(/TS 36\.413 v/)).toBeVisible();
    expect(within(popup).queryByRole("table")).toBeNull();
  });

  it("given no pack, then only the tab Spec opens", async () => {
    const root = serveStaticRoot();
    openPage("?step=s2&tab=hex");

    expect(await screen.findByRole("table")).toBeVisible();
    expect(screen.getByRole("tab", { name: "Spec" })).toHaveAttribute(
      "aria-selected",
      "true",
    );
    expect(screen.getByRole("tab", { name: "Decoded" })).toBeDisabled();
    expect(screen.getByRole("tab", { name: "Hex" })).toBeDisabled();
    expect(root.listPaths().join()).not.toContain("/messages/");
  });

  it("given an absent message file, then the tab Spec still works", async () => {
    servePack({ [DETAIL_PATH]: 404 });
    openPage("?step=s2");

    expect(await screen.findByRole("alert")).toHaveTextContent(DETAIL_PATH);
    await userEvent.click(screen.getByRole("tab", { name: "Spec" }));
    expect(await screen.findByRole("table")).toBeVisible();
  });

  it("given another step, when it is chosen, then the tab stays", async () => {
    servePack({
      [`evidence/${PACK}/messages/1540.0.json`]: makeDetail("1540.0"),
    });
    const router = openPage("?step=s2&tab=hex&ie=0.0.1");
    await screen.findByRole("dialog");

    await userEvent.click(screen.getByRole("link", { name: /^6/ }));

    expect(router.state.location.search).toBe("?step=s6&tab=hex");
    expect(
      await screen.findByText(/được gán theo vị trí, không theo loại/),
    ).toBeVisible();
  });

  it("given an open popup, when Escape is pressed, then the step has focus", async () => {
    servePack();
    const router = openPage("?step=s2&tab=hex&ie=0");
    await screen.findByRole("dialog");

    await userEvent.keyboard("{Escape}");

    await waitFor(() => {
      expect(screen.queryByRole("dialog")).toBeNull();
    });
    expect(router.state.location.search).toBe("");
    expect(screen.getByRole("link", { name: /^2/ })).toHaveFocus();
  });

  it("given closed words of the author, then the next popup keeps that", async () => {
    servePack();
    usePreferences.setState({ isExplanationOpen: false });
    openPage("?step=s2");

    await screen.findByRole("dialog");
    expect(document.querySelector("details")).not.toHaveAttribute("open");
  });
});
