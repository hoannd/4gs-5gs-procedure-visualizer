import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ROUTES } from "../src/app/routes";
import type { BuiltVariant } from "../src/schema/built-content-1.gen";
import { usePreferences } from "../src/ui/preferences";
import { makeBindings, makeEvidenceIndex, makePack } from "./evidence";
import { readBuiltFile, readContentRev, serveStaticRoot } from "./static-root";

const PACK = "ep-3f9a0c11d2e7-1";
const HTML = '<img src=x onerror="alert(1)"> & <b>x</b>';

/** 4g/3a with HTML in a label and in a node, on two screens. */
async function openPage(privacyProfile: "pseudonymized" | "none" = "none") {
  const rev = await readContentRev();
  const path = `scenario/${rev}/4g/3a.json`;
  const variant = (await readBuiltFile(path)) as BuiltVariant;
  const [first] = variant.screens;
  const [step] = first?.steps ?? [];
  if (!first || !step) {
    throw new Error("the example has no step");
  }
  step.label = { vi: HTML };
  const second = { ...first, key: "second", title: { vi: "Second" } };
  serveStaticRoot({
    [path]: { ...variant, screens: [first, second] },
    ...(privacyProfile !== "none" && {
      "evidence/index.json": makeEvidenceIndex(PACK, [makePack(PACK)]),
      [`evidence/${PACK}/bindings.json`]: {
        ...makeBindings(PACK),
        roles: { enb: "eNB-A", mme: "<i>M</i>" },
      },
    }),
  });
  const router = createMemoryRouter(ROUTES, {
    initialEntries: ["/s/4g/3a/main"],
  });
  render(<RouterProvider router={router} />);
  await userEvent.click(await screen.findByText("Xuất và in"));
  return { rev };
}

/** The files that the page gives to the browser, by their name. */
function catchFiles(): Map<string, Blob> {
  const files = new Map<string, Blob>();
  const blobs = new Map<string, Blob>();
  Object.assign(URL, {
    createObjectURL: (blob: Blob) => {
      const address = `blob:${String(blobs.size)}`;
      blobs.set(address, blob);
      return address;
    },
    revokeObjectURL: vi.fn(),
  });
  vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(function (
    this: HTMLAnchorElement,
  ) {
    files.set(this.download, blobs.get(this.href) ?? new Blob());
  });
  return files;
}

async function readFile(files: Map<string, Blob>, name: string) {
  const text = (await files.get(name)?.text()) ?? "";
  const file = new DOMParser().parseFromString(text, "image/svg+xml");
  return {
    file,
    texts: [...file.querySelectorAll("text")].map((item) => item.textContent),
  };
}

const save = () => userEvent.click(screen.getByText("Tải file"));

beforeEach(() => {
  usePreferences.setState(usePreferences.getInitialState(), true);
});

describe("Export of the diagram", () => {
  it("given HTML in a label and in a node, then the file has it as text", async () => {
    const files = catchFiles();
    const { rev } = await openPage("pseudonymized");
    await save();

    expect([...files.keys()]).toEqual(["4g-3a-main.svg"]);
    const { file, texts } = await readFile(files, "4g-3a-main.svg");
    expect(file.querySelector("parsererror")).toBeNull();
    expect(texts.join(" ")).toContain("onerror=");
    expect(texts).toContain("<i>M</i>");
    const names = new Set(
      [...file.querySelectorAll("*")].map((item) => item.localName),
    );
    expect(
      [...names].filter(
        (name) => !/^(svg|g|title|rect|line|path|circle|text)$/.test(name),
      ),
    ).toEqual([]);
    const attributes = [...file.querySelectorAll("svg *")].flatMap((item) =>
      item.getAttributeNames(),
    );
    expect(
      attributes.filter((name) => /^(on|aria|data|class|role|href)/.test(name)),
    ).toEqual([]);
    expect(texts.join(" ")).toContain(rev);
    expect(texts.join(" ")).toContain(PACK);
    expect(texts.join(" ")).toMatch(/\d{4}-\d\d-\d\d/);
  });

  it("given no states, then nothing of the pack is in the file", async () => {
    const files = catchFiles();
    await openPage("pseudonymized");
    await userEvent.click(screen.getByLabelText("Trạng thái gói tin"));
    await save();

    const { texts } = await readFile(files, "4g-3a-main.svg");
    expect(texts.join(" ")).not.toContain(PACK);
    expect(texts).not.toContain("eNB-A");
  });

  it("given a folded phase, then the file opens it, or not", async () => {
    const files = catchFiles();
    await openPage();
    await userEvent.click(screen.getByText("Gập hết phase"));
    await save();
    const opened = await readFile(files, "4g-3a-main.svg");
    expect(opened.texts.join(" ")).toContain("onerror=");

    await userEvent.click(screen.getByLabelText("Mở hết phase"));
    await userEvent.click(screen.getByLabelText("Nguồn gốc ở chân hình"));
    await save();
    const folded = await readFile(files, "4g-3a-main.svg");
    expect(folded.texts.join(" ")).not.toContain("onerror=");
    expect(folded.texts.length).toBeLessThan(opened.texts.length);
    expect(folded.texts.join(" ")).not.toMatch(/\d{4}-\d\d-\d\d/);
  });

  it("given all screens, then each one is a file", async () => {
    const files = catchFiles();
    await openPage();
    await userEvent.selectOptions(screen.getByLabelText("Phạm vi"), "true");
    await save();

    expect([...files.keys()]).toEqual(["4g-3a-main.svg", "4g-3a-second.svg"]);
  });

  it("given a browser that cannot draw a PNG, then the page tells it", async () => {
    const files = catchFiles();
    vi.stubGlobal(
      "Image",
      class {
        decode = () => Promise.reject(new Error("no image"));
      },
    );
    await openPage();
    await userEvent.selectOptions(screen.getByLabelText("Định dạng"), "3");
    await save();

    expect(await screen.findByRole("alert")).toHaveTextContent("cỡ nhỏ hơn");
    expect(files.size).toBe(0);
  });
});

describe("Copy for paper", () => {
  it("given a folded phase, when the browser prints, then all steps are there twice and go away", async () => {
    await openPage("pseudonymized");
    await userEvent.click(screen.getByText("Gập hết phase"));
    const getCopy = () => document.querySelector(".print-copy");
    expect(getCopy()).toBeNull();

    fireEvent(window, new Event("beforeprint"));

    const copy = getCopy();
    const variant = (await readBuiltFile(
      `scenario/${await readContentRev()}/4g/3a.json`,
    )) as BuiltVariant;
    const count = variant.screens[0]?.steps.length;
    expect(copy?.querySelectorAll(".diagram-step")).toHaveLength(count ?? 0);
    expect(copy?.querySelectorAll(".steps .step")).toHaveLength(count ?? 0);
    expect(copy?.querySelectorAll("thead svg")).toHaveLength(1);
    expect(copy).toHaveTextContent(PACK);

    fireEvent(window, new Event("afterprint"));
    await waitFor(() => {
      expect(getCopy()).toBeNull();
    });
  });
});
