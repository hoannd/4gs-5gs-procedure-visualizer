import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it } from "vitest";

import { ROUTES } from "../src/app/routes";
import type { DetailNode } from "../src/schema/message-detail-1.gen";
import type { SpecEntry, SpecIE } from "../src/schema/spec-entry-1.gen";
import { usePreferences } from "../src/ui/preferences";
import { makeBindings, makeEvidenceIndex, makePack } from "./evidence";
import { makeDetail } from "./message-detail";
import { readBuiltFile, readContentRev, serveStaticRoot } from "./static-root";

const PACK = "ep-3f9a0c11d2e7-1";

function makeIE(id: string, changes: Partial<SpecIE> = {}): SpecIE {
  return {
    id,
    name: `${id} name`,
    presence: "O",
    type: null,
    ref: null,
    condition: null,
    attrs: {},
    field_hints: [],
    children: [],
    ...changes,
  };
}

const HALF = { length: "1/2" };
const IES = [
  makeIE("Cause", { name: "Cause", presence: "M" }),
  makeIE("Reason", { children: [makeIE("Detail", { presence: "M" })] }),
  makeIE("Identity", { presence: "M" }),
  makeIE("Odd"),
  makeIE("List", { children: [makeIE("Member", { presence: "M" })] }),
  makeIE("Type", { attrs: HALF }),
  makeIE("Spare", { presence: "M", attrs: HALF }),
  makeIE("Path", { presence: "M", attrs: { in: "path" } }),
];

/** An IE of the message: its code, and then its value. */
function makePart(
  label: string,
  offset: number,
  changes: Partial<DetailNode> = {},
  children: DetailNode[] = [],
): DetailNode {
  const node = { kind: "field", source: 0, length: 1 } as const;
  return {
    ...node,
    label,
    offset,
    length: 2,
    field: "part",
    children: [
      { ...node, label: "Code", field: "part.code", offset },
      { ...node, label: `Value ${String(offset + 1)}`, offset: offset + 1 },
      ...children,
    ],
    ...changes,
  };
}

const PARTS = [
  makePart("Cause: 20", 32, { spec_ie: "Cause" }),
  makePart("Odd part", 34, { spec_ie: "Odd", quality: "unknown" }),
  ...[36, 38, 40, 42].map((offset) =>
    makePart(
      `List ${String(offset)}`,
      offset,
      { spec_ie: "List" },
      offset === 42
        ? []
        : [
            {
              label: `Member ${String(offset)}`,
              kind: "field",
              spec_ie: "Member",
            },
          ],
    ),
  ),
  makePart("Type: 1", 44, { spec_ie: "Type" }),
  makePart("Newer part", 46),
];

async function openSpec(
  tree: DetailNode[] = PARTS,
  search = "&tab=spec",
  ies: SpecIE[] = IES,
) {
  const rev = await readContentRev();
  const path = `spec/${rev}/s1ap.UEContextReleaseRequest.json`;
  const entry = (await readBuiltFile(path)) as SpecEntry;
  serveStaticRoot({
    "evidence/index.json": makeEvidenceIndex(PACK, [makePack(PACK)]),
    [`evidence/${PACK}/bindings.json`]: makeBindings(PACK),
    [`evidence/${PACK}/messages/1532.0.json`]: makeDetail("1532.0", { tree }),
    [path]: { ...entry, ies } satisfies SpecEntry,
  });
  const router = createMemoryRouter(ROUTES, {
    initialEntries: [`/s/4g/3a/main?step=s2${search}`],
  });
  render(<RouterProvider router={router} />);
  await screen.findByRole("dialog");
  return router;
}

async function findRow(name: string) {
  const cell = await screen.findByRole("rowheader", {
    name: new RegExp(`${name}( name)?$`),
  });
  const row = cell.closest("tr");
  if (!row) {
    throw new Error(`no row of ${name}`);
  }
  return row;
}

beforeEach(() => {
  usePreferences.setState(usePreferences.getInitialState(), true);
});

describe("Tab Spec with a message", () => {
  it("given an IE of each state of table D5-7, then its row tells it", async () => {
    await openSpec();

    const present = await findRow("Cause");
    expect(present.dataset.state).toBe("present");
    expect(present).toHaveTextContent("Cause: 20");
    const absent = await findRow("Reason");
    expect(absent.dataset.state).toBe("absent");
    expect(absent).toHaveTextContent("vắng");
    const missing = await findRow("Identity");
    expect(missing.dataset.state).toBe("missing");
    expect(missing).toHaveTextContent("⚠ Vắng, dù spec ghi là bắt buộc");
    const unreadable = await findRow("Odd");
    expect(unreadable.dataset.state).toBe("unreadable");
    expect(unreadable).toHaveTextContent("Byte: 22 23");
    const others = document.querySelectorAll('[data-state="outside"]');
    expect([...others].map((row) => row.textContent)).toEqual(["Newer part"]);
  });

  it("given an IE that the message cannot show, then nothing warns", async () => {
    await openSpec();

    expect(await findRow("Spare")).toHaveTextContent(/nửa octet/);
    expect(await findRow("Path")).toHaveTextContent(/ngoài thân message/);
    expect(document.querySelectorAll('[data-state="missing"]')).toHaveLength(2);
  });

  it("given a list, then each value is there, and what one of them lacks", async () => {
    await openSpec();

    const list = await findRow("List");
    expect(within(list).getByText("và 1 giá trị nữa")).toBeVisible();
    expect(within(list).getByText("List 42")).not.toBeVisible();
    expect(await findRow("Member")).toHaveTextContent(
      "Member 36Member 38Member 40⚠ Vắng ở 1 chỗ",
    );
  });

  it("given a value, when it is chosen, then its node is chosen, and back", async () => {
    const router = await openSpec();

    await userEvent.click(
      await screen.findByRole("button", { name: "Odd part" }),
    );

    expect(router.state.location.search).toBe("?step=s2&tab=decoded&ie=1");
    expect(screen.getByRole("treeitem", { selected: true })).toHaveTextContent(
      "Odd part",
    );
    expect(screen.getByRole("tree")).toHaveFocus();

    await userEvent.click(
      screen.getByRole("button", { name: "Xem trong Spec" }),
    );

    expect(router.state.location.search).toContain("tab=spec");
    const row = await findRow("Odd");
    expect(row).toHaveAttribute("aria-current", "true");
    expect(row).toHaveFocus();
  });

  it("given a node outside the entry, then it has no way to the tab Spec", async () => {
    await openSpec(PARTS, "&ie=7");

    await screen.findByRole("tree");
    expect(
      screen.getByRole("button", { name: "Xem trong Spec" }),
    ).toBeDisabled();
  });

  it("given an absent IE, then a person can open its parts", async () => {
    await openSpec();
    const row = await findRow("Reason");
    expect(screen.queryByText("Detail name")).toBeNull();

    await userEvent.click(within(row).getByRole("button", { name: /^Mở/ }));

    // An optional IE that is absent does not make its parts missing.
    expect((await findRow("Detail")).dataset.state).toBe("absent");
  });

  it("given only the present IEs, then a missing one stays", async () => {
    await openSpec();
    await findRow("Cause");

    await userEvent.click(
      screen.getByRole("button", { name: "Chỉ IE có mặt" }),
    );

    expect(screen.queryByText("Reason name")).toBeNull();
    expect((await findRow("Identity")).dataset.state).toBe("missing");
    expect((await findRow("Cause")).dataset.state).toBe("present");
  });

  it("given a message without any IE, then no IE is called missing", async () => {
    await openSpec([{ label: "Ciphered", kind: "field" }]);

    expect(await screen.findByText(/Không IE nào của message/)).toBeVisible();
    expect(document.querySelector("[data-state='missing']")).toBeNull();
    expect((await findRow("Identity")).textContent).not.toContain("⚠");
  });

  it("given a message without any IE and a very long entry, then it starts closed", async () => {
    const parts = Array.from({ length: 1000 }, (_, index) =>
      makeIE(`Part ${String(index)}`),
    );
    const long = [makeIE("Form", { children: parts })];
    await openSpec([{ label: "Empty", kind: "field" }], undefined, long);

    const form = await findRow("Form");
    expect(screen.getAllByRole("rowheader")).toHaveLength(1);
    await userEvent.click(within(form).getByRole("button", { name: /^Mở/ }));
    expect(document.querySelectorAll("tbody th")).toHaveLength(1001);
  });

  it("given a key IE, then its row has the star and the reason", async () => {
    await openSpec();

    const star = within(await findRow("Cause")).getByRole("img", {
      name: /^IE cần chú ý: ./,
    });
    expect(star).toHaveTextContent("★");
  });
});
