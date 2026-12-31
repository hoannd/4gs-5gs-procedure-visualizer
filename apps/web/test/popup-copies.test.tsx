import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ROUTES } from "../src/app/routes";
import type {
  AnnotationsDocument,
  EvidencePack,
} from "../src/schema/evidence-pack-1.gen";
import { usePreferences } from "../src/ui/preferences";
import { makeBindings, makeEvidenceIndex, makePack } from "./evidence";
import { makeDetail } from "./message-detail";
import { readContentRev, serveStaticRoot } from "./static-root";

const PACK = "ep-3f9a0c11d2e7-1";
const HASH = "0".repeat(64);
const PACK_FILE: EvidencePack = {
  schema_version: 1,
  pack_id: PACK,
  variant: "4g/3a",
  instance_id: "pi-3f9a0c11d2e7-1",
  outcome: "success::normal",
  content_rev: "c0ffee1",
  manifest_id: "mf-0123456789ab",
  wireshark: "4.6.11",
  trace_id12: "3f9a0c11d2e7",
  privacy_profile: "pseudonymized",
  status: "published",
  supersedes: null,
  prepared_by: "analyst01",
  approved_by: "reviewer02",
  approved_at: "2026-12-30T01:02:03Z",
  counts: { BOUND: 1, BOUND_MULTI: 0, CIPHERED: 1, NO_PACKET: 0 },
  files: [{ path: "bindings.json", sha256: HASH }],
};
const NOTES: AnnotationsDocument = {
  schema_version: 1,
  pack_id: PACK,
  annotations: [
    {
      target: "step:4g/3a/main/s2",
      origin: "human",
      author: "analyst01",
      accepted_by: null,
      text: "Note of the step",
    },
    {
      target: "message:1532.0",
      origin: "ai_draft",
      author: "model",
      accepted_by: "reviewer02",
      text: "Note of the message",
    },
    {
      target: "step:4g/3a/main/s6",
      origin: "human",
      author: "analyst01",
      accepted_by: null,
      text: "Note of another step",
    },
  ],
};

function openStep(
  search = "?step=s2",
  changes: Parameters<typeof serveStaticRoot>[0] = {},
) {
  const root = serveStaticRoot({
    "evidence/index.json": makeEvidenceIndex(PACK, [makePack(PACK)]),
    [`evidence/${PACK}/bindings.json`]: makeBindings(PACK),
    [`evidence/${PACK}/pack.json`]: PACK_FILE,
    [`evidence/${PACK}/messages/1532.0.json`]: makeDetail("1532.0"),
    [`evidence/${PACK}/messages/1540.0.json`]: makeDetail("1540.0"),
    ...changes,
  });
  const router = createMemoryRouter(ROUTES, {
    initialEntries: [`/s/4g/3a/main${search}`],
  });
  render(<RouterProvider router={router} />);
  return root;
}

/** `userEvent.setup` gives the page a clipboard of its own. */
function setUpClipboard() {
  const user = userEvent.setup();
  vi.stubGlobal("isSecureContext", true);
  return {
    user,
    press: async (name: string) => {
      await user.click(await screen.findByRole("button", { name }));
      return navigator.clipboard.readText();
    },
  };
}

beforeEach(() => {
  usePreferences.setState(usePreferences.getInitialState(), true);
});

describe("Facts about the frame", () => {
  it("given closed facts, when they open, then table E4-9 is there", async () => {
    openStep("?step=s6", {
      [`evidence/${PACK}/messages/1540.0.json`]: makeDetail("1540.0", {
        frame: {
          number: 1540,
          ts: 1_796_117_400_250_000_000,
          len: 90,
          cap_len: 48,
          capture_point: "s1-mme",
        },
        summary: {
          protocol: "s1ap",
          msg_type: "s1ap.UEContextReleaseRequest",
          msg_name: "UE Context Release Request",
          src: "10.0.0.1",
          dst: "10.0.0.2",
        },
      }),
    });
    const summary = await screen.findByText("Thông tin frame");
    expect(screen.queryByText("Message key")).toBeNull();

    await userEvent.click(summary);

    const facts = summary.closest("details");
    await within(facts as HTMLElement).findByText("mf-0123456789ab");
    for (const text of [
      "1540.0",
      "+250.0 ms từ message của bước trước",
      "frame 90 byte, message 16 byte",
      "chỉ còn 48 byte",
      "s1-mme",
      "10.0.0.1 → 10.0.0.2",
      "Wireshark 4.6.11",
      "không mã hoá",
      "mf-0123456789ab",
      PACK,
      "reviewer02 duyệt ngày 2026-12-30",
    ]) {
      expect(facts).toHaveTextContent(text);
    }
  });
});

describe("Notes of a pack", () => {
  it("given notes, then the popup has those of its step and message", async () => {
    openStep("?step=s2", {
      [`evidence/${PACK}/pack.json`]: {
        ...PACK_FILE,
        files: [{ path: "annotations.json", sha256: HASH }],
      },
      [`evidence/${PACK}/annotations.json`]: NOTES,
    });

    expect(await screen.findByText("Note of the step")).toBeVisible();
    expect(screen.getByText("Note of the message")).toBeVisible();
    expect(
      screen.getByText("model, do AI đề xuất, đã được reviewer02 chấp nhận"),
    ).toBeVisible();
    expect(screen.queryByText("Note of another step")).toBeNull();
  });

  it("given a pack without notes, then the page does not ask for them", async () => {
    const root = openStep();
    await screen.findByRole("tree");

    expect(root.listPaths().join()).toContain("/pack.json");
    expect(root.listPaths().join()).not.toContain("annotations.json");
  });
});

describe("Copies of the popup", () => {
  it("given a node, then each button copies its part", async () => {
    openStep("?step=s2&ie=0.0.1");
    const { press } = setUpClipboard();

    expect(await press("Chép dòng")).toBe("Cause");
    expect(await press("Chép nhánh")).toBe(
      "Cause\n  radioNetwork: user-inactivity (20)",
    );
    expect(await press("Chép tên field")).toBe("s1ap.Cause");
    expect(await press("Chép byte")).toBe("28 29 2a 2b");
  });

  it("given the links, then the short one has only the step", async () => {
    openStep("?step=s2&tab=hex&ie=0.0.1");
    const { press } = setUpClipboard();
    await screen.findByText(/initiatingMessage › Cause/);
    const rev = await readContentRev();
    const place = `${window.location.origin}/s/4g/3a/main?step=s2`;

    expect(await press("Chép link ngắn")).toBe(place);
    expect(await press("Chép link đầy đủ")).toBe(
      `${place}&pack=${PACK}&tab=hex&ie=0.0.1&rev=${rev}`,
    );
    const summary = await press("Chép tóm tắt");
    expect(summary.split("\n")).toEqual([
      "2 UE Context Release Request",
      expect.stringMatching(/^eNB → MME, S1-MME$/),
      "Có gói",
      place,
    ]);
  });

  it("given real data, then the first copy of the visit tells it", async () => {
    // Another test can have used up the only notice of a visit. This test is
    // the last one, because the page loads its modules again after it.
    vi.resetModules();
    const { useCopying } = await import("../src/popup/use-copying");
    function Copies() {
      const { copy, notice } = useCopying();
      return (
        <>
          <button
            type="button"
            onClick={() => {
              copy("text", { isRealData: true });
            }}
          >
            Copy
          </button>
          <p role="status">{notice}</p>
        </>
      );
    }
    const { press } = setUpClipboard();
    render(<Copies />);

    await press("Copy");
    expect(await screen.findByText(/dữ liệu thật/)).toBeVisible();
    await press("Copy");
    expect(await screen.findByText("Đã chép.")).toBeVisible();
  });
});
