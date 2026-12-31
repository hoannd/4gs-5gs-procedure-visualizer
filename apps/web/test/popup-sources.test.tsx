import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it } from "vitest";

import { ROUTES } from "../src/app/routes";
import { listMessageRanges } from "../src/popup/data-sources";
import type { MessageDetail } from "../src/schema/message-detail-1.gen";
import { usePreferences } from "../src/ui/preferences";
import { makeBindings, makeEvidenceIndex, makePack } from "./evidence";
import { makeDetail } from "./message-detail";
import { serveStaticRoot } from "./static-root";

const PACK = "ep-3f9a0c11d2e7-1";
const JSON_BODY = '{"supi":"imsi-1","list":[7]}';

function openMessage(search: string, changes: Partial<MessageDetail>) {
  serveStaticRoot({
    "evidence/index.json": makeEvidenceIndex(PACK, [makePack(PACK)]),
    [`evidence/${PACK}/bindings.json`]: makeBindings(PACK),
    [`evidence/${PACK}/messages/1532.0.json`]: makeDetail("1532.0", changes),
  });
  const router = createMemoryRouter(ROUTES, {
    initialEntries: [`/s/4g/3a/main?step=s2${search}`],
  });
  render(<RouterProvider router={router} />);
  return router;
}

function listMarked(mark: string) {
  const cells = document.querySelectorAll<HTMLElement>(
    `.hex-digits [data-${mark}]`,
  );
  return [...cells].map((cell) => Number(cell.dataset.offset));
}

function makeComparedSources(): Pick<MessageDetail, "sources" | "privacy"> {
  const [frame] = makeDetail("1532.0").sources;
  const original = Uint8Array.from({ length: 48 }, (_, index) => index);
  original[36] = 0xff;
  return {
    sources: [
      { ...frame, kind: "deciphered", note: "nas-0003, open" },
      {
        ...frame,
        id: 1,
        name: "Original",
        kind: "original",
        bytes: btoa(String.fromCharCode(...original)),
      },
    ],
    privacy: {
      profile: "pseudonymized",
      masked: [{ source: 1, offset: 35, length: 1 }],
    },
  };
}

function makeJsonMessage(): Partial<MessageDetail> {
  const { sources, tree } = makeDetail("1532.0");
  const makeNode = (label: string, offset: number, length: number) => ({
    label,
    source: 1,
    offset,
    length,
  });
  return {
    sources: [
      sources[0],
      {
        id: 1,
        name: "Body",
        length: JSON_BODY.length,
        bytes: btoa(JSON_BODY),
      },
    ],
    tree: [
      ...tree.slice(0, 1),
      {
        ...makeNode("Object", 0, JSON_BODY.length),
        kind: "proto",
        children: [
          {
            ...makeNode("Member: supi", 1, 15),
            children: [
              makeNode("Key: supi", 1, 6),
              makeNode("String value: imsi-1", 8, 8),
            ],
          },
          makeNode("Member: list", 17, 10),
        ],
      },
    ],
    bodies: [
      { source: 1, offset: 0, length: JSON_BODY.length, format: "json" },
    ],
    privacy: {
      profile: "raw",
      masked: [{ source: 1, offset: 14, length: 1 }],
    },
  };
}

beforeEach(() => {
  usePreferences.setState(usePreferences.getInitialState(), true);
});

describe("Blocks of bytes in the tab Hex", () => {
  it("given bytes that PSIM changed, when compared, then they are marked", async () => {
    openMessage("&tab=hex&ie=0.0.0", makeComparedSources());

    expect(
      await screen.findByText(/sau khi PSIM ghi bản rõ/),
    ).toHaveTextContent("(nas-0003, open)");
    expect(listMarked("changed")).toEqual([]);

    await userEvent.click(
      screen.getByRole("checkbox", { name: "So với byte gốc" }),
    );
    expect(listMarked("changed")).toEqual([36]);
    expect(screen.getByText("Khác 1 byte")).toBeVisible();
  });

  it("given the original bytes, then nodes and marks are at the same place", async () => {
    const router = openMessage("&tab=hex&ie=0.0.0", makeComparedSources());
    usePreferences.setState({ isComparingBytes: true });

    await userEvent.selectOptions(
      await screen.findByLabelText("Khối byte"),
      "Original (48)",
    );

    const view = screen.getByRole("group", { name: "Byte của message" });
    expect(within(view).getByText("ff")).toHaveAttribute("data-changed");
    expect(screen.getByText(/trước khi PSIM ghi bản rõ/)).toBeVisible();
    expect(listMarked("selected")).toEqual([34, 35]);
    expect(listMarked("masked")).toEqual([35]);
    expect(listMarked("pdu")).toHaveLength(16);

    await userEvent.click(within(view).getByText("2a"));
    expect(router.state.location.search).toContain("ie=0.0.1.0");
    expect(listMarked("selected")).toEqual([42]);
  });

  it("given one block, then nobody can compare it", async () => {
    openMessage("&tab=hex", {});

    await screen.findByRole("group", { name: "Byte của message" });
    expect(screen.queryByRole("checkbox", { name: /byte gốc/ })).toBeNull();
    expect(document.querySelector(".source-note")).toBeNull();
  });

  it("given a joined message, then its parts name their frames", async () => {
    const [frame] = makeDetail("1532.0").sources;
    openMessage("&tab=hex", {
      sources: [
        frame,
        {
          id: 1,
          name: "Joined",
          kind: "reassembled",
          length: 3,
          bytes: btoa("{1}"),
          fragments: [
            { frame: 1530, offset: 0, length: 1 },
            {
              frame: 1532,
              offset: 1,
              length: 2,
              place: { source: 0, offset: 20 },
            },
          ],
        },
      ],
      pdu: { source: 1, offset: 0, length: 3 },
      tree: [{ label: "All", source: 1, offset: 0, length: 3 }],
    });

    expect(
      await screen.findByText("Khối này được ghép từ các frame 1530, 1532."),
    ).toBeVisible();
    expect(listMarked("pdu")).toEqual([0, 1, 2]);

    await userEvent.selectOptions(screen.getByLabelText("Khối byte"), "0");
    expect(listMarked("pdu")).toEqual([20, 21]);
    expect(screen.getByText("Các mảnh còn lại ở frame 1530.")).toBeVisible();
  });

  it("given two messages in a joined block, then only one is marked", () => {
    const [frame] = makeDetail("1532.0").sources;
    const detail = makeDetail("1532.0", {
      sources: [
        frame,
        {
          id: 1,
          name: "Joined",
          length: 9,
          bytes: btoa("123456789"),
          fragments: [
            {
              frame: 1532,
              offset: 4,
              length: 5,
              place: { source: 0, offset: 30 },
            },
          ],
        },
      ],
      pdu: { source: 1, offset: 6, length: 2 },
      tree: [],
    });

    expect(listMessageRanges(detail)).toEqual([
      { source: 1, offset: 6, length: 2 },
      { source: 0, offset: 32, length: 2 },
    ]);
  });
});

describe("JSON body in the tab Decoded", () => {
  it("given a JSON body, when shown as text, then it shares the node", async () => {
    const router = openMessage("", makeJsonMessage());

    await userEvent.click(
      await screen.findByRole("checkbox", { name: "Body ở dạng văn bản JSON" }),
    );
    const text = screen.getByRole("group", {
      name: "Body JSON ở dạng văn bản",
    });
    expect(screen.queryByRole("tree")).toBeNull();
    expect(
      [...text.querySelectorAll(".json-line")].map((line) => line.textContent),
    ).toEqual(["{", '"supi": "imsi-1",', '"list": [', "7", "]", "}"]);

    const value = within(text).getByText('"imsi-1"');
    expect(value).toHaveAttribute("data-masked");
    await userEvent.click(value);
    expect(router.state.location.search).toContain("ie=1.0.1");
    expect(value).toHaveAttribute("data-selected");
    expect(listMarked("selected")).toEqual([8, 9, 10, 11, 12, 13, 14, 15]);

    await userEvent.click(screen.getByRole("checkbox", { name: /JSON/ }));
    expect(screen.getByRole("treeitem", { selected: true })).toHaveTextContent(
      "String value: imsi-1",
    );
  });

  it("given the keyboard, then it moves between names and values", async () => {
    usePreferences.setState({ isBodyText: true });
    const router = openMessage("", makeJsonMessage());
    const text = await screen.findByRole("group", {
      name: "Body JSON ở dạng văn bản",
    });
    const readNode = () =>
      new URLSearchParams(router.state.location.search).get("ie");

    text.focus();
    const seen = [];
    for (const key of ["Down", "Down", "Down", "Down", "Up", "Up"]) {
      await userEvent.keyboard(`{Arrow${key}}`);
      seen.push(readNode());
    }
    expect(seen).toEqual(["1.0.0", "1.0.1", "1.1", "1.1", "1.0.1", "1.0.0"]);
  });

  it("given no JSON body, then the tree shows without a choice", async () => {
    usePreferences.setState({ isBodyText: true });
    openMessage("", {});

    expect(await screen.findByRole("tree")).toBeVisible();
    expect(screen.queryByRole("checkbox", { name: /JSON/ })).toBeNull();
  });
});
