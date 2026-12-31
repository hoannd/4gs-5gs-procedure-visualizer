import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it } from "vitest";

import { ROUTES } from "../src/app/routes";
import type { PackBinding } from "../src/schema/evidence-pack-1.gen";
import { usePreferences } from "../src/ui/preferences";
import { makeBindings, makeEvidenceIndex, makePack } from "./evidence";
import { makeDetail } from "./message-detail";
import { serveStaticRoot } from "./static-root";

const PACK = "ep-3f9a0c11d2e7-1";
const KEY = "1532.0";

const NO_PACKET = {
  state: "NO_PACKET",
  message_keys: [],
  method: "none",
} as const;
const BY_POSITION = {
  state: "CIPHERED",
  message_keys: [KEY],
  method: "positional",
} as const;
const BY_TIME = {
  state: "CIPHERED",
  message_keys: [],
  method: "window",
} as const;

/** Table E4-6, without `no_evidence`, which no binding has. */
const REASONS = [
  [
    "not_observable:Uu",
    NO_PACKET,
    "Message đi trên giao diện vô tuyến; trace mạng lõi không có nó",
  ],
  ["interface_missing:S11", NO_PACKET, "Trace này không bắt giao diện đó"],
  [
    "not_found",
    NO_PACKET,
    "Trace có giao diện này, nhưng không tìm thấy message của bước",
  ],
  [
    "same_node",
    NO_PACKET,
    "Hai chức năng nằm trên cùng một node; message không đi ra mạng",
  ],
  [
    "ciphered_not_assigned",
    NO_PACKET,
    "Có message mã hoá ở khoảng này, nhưng không rõ message nào là của bước",
  ],
  [
    "role_conflict:mme",
    NO_PACKET,
    "Có message đúng loại, nhưng ở một node khác với node của lifeline MME",
  ],
  [
    "nas_no_key",
    BY_POSITION,
    "Message NAS bị mã hoá, và không có key cho ngữ cảnh này",
  ],
  [
    "nas_verify_failed",
    BY_POSITION,
    "Có key, nhưng kết quả giải mã không qua được phép kiểm",
  ],
  [
    "nas_fragmented",
    BY_POSITION,
    "Message NAS nằm trên nhiều frame; chưa hỗ trợ giải mã",
  ],
  [
    "nas_no_context",
    BY_POSITION,
    "Message NAS bị mã hoá, và trace không cho biết ngữ cảnh bảo mật của nó",
  ],
  [
    "nas_partly_ciphered",
    BY_POSITION,
    "Một phần của message NAS bị mã hoá; chưa hỗ trợ đọc phần đó",
  ],
  ["tls_no_secret", BY_TIME, "Kết nối TLS không có secret trong key log"],
  ["tls_no_handshake", BY_TIME, "Trace không có phần đầu của kết nối TLS"],
  [
    "tls_no_client_hello",
    BY_TIME,
    "Trace có phần mở kết nối, nhưng thiếu Client Hello của TLS",
  ],
  [
    "tls_verify_failed",
    BY_TIME,
    "Có secret, nhưng không đọc được message của kết nối TLS",
  ],
] as const;

type Changes = Partial<Omit<PackBinding, "message_keys">> & {
  message_keys: readonly string[];
};

function servePack(changes: Changes) {
  const document = makeBindings(PACK);
  document.bindings = document.bindings.map((binding) =>
    binding.step === "4g/3a/main/s2"
      ? { ...binding, ...changes, message_keys: [...changes.message_keys] }
      : binding,
  );
  return serveStaticRoot({
    "evidence/index.json": makeEvidenceIndex(PACK, [makePack(PACK)]),
    [`evidence/${PACK}/bindings.json`]: document,
    [`evidence/${PACK}/messages/${KEY}.json`]: makeDetail(KEY, {
      cipher_state: "ciphered",
      tree: [
        {
          label: "NAS",
          kind: "proto",
          source: 0,
          offset: 32,
          length: 16,
          children: [
            {
              label: "Ciphered message",
              quality: "ciphered",
              source: 0,
              offset: 40,
              length: 8,
            },
          ],
        },
      ],
    }),
  });
}

async function openPopup(search = "?step=s2") {
  const router = createMemoryRouter(ROUTES, {
    initialEntries: [`/s/4g/3a/main${search}`],
  });
  render(<RouterProvider router={router} />);
  return screen.findByRole("dialog");
}

function getOpenTab() {
  return screen.getByRole("tab", { selected: true }).textContent;
}

beforeEach(() => {
  usePreferences.setState(usePreferences.getInitialState(), true);
});

describe("Reason of a step without a readable message", () => {
  it.each(REASONS)(
    "given %s, then its sentence and its tab open",
    async (reason, binding, sentence) => {
      servePack({ ...binding, reason });
      const popup = await openPopup();

      const line = within(popup).getByText(sentence);
      expect(line).toBeVisible();
      expect(line.classList.contains("notice")).toBe(reason === "not_found");
      const isCiphered = binding.state === "CIPHERED";
      expect(getOpenTab()).toBe(isCiphered ? "Decoded" : "Spec");
      const hex = screen.getByRole<HTMLButtonElement>("tab", { name: "Hex" });
      expect(hex.disabled).toBe(binding !== BY_POSITION);
    },
  );

  it("given no pack, then the popup says that there is no trace yet", async () => {
    serveStaticRoot();
    const popup = await openPopup();

    expect(popup).toHaveTextContent("Không có gói");
    expect(popup).toHaveTextContent("Biến thể này chưa có trace được xuất bản");
    expect(getOpenTab()).toBe("Spec");
  });

  it("given the words of a reviewer, then the popup shows them", async () => {
    servePack({ ...NO_PACKET, reason: "<b>Cell</b>: chưa bắt" });
    const popup = await openPopup();

    expect(within(popup).getByText("<b>Cell</b>: chưa bắt")).toBeVisible();
  });

  it("given a link to another tab, then the reason does not change it", async () => {
    servePack({ ...BY_POSITION, reason: "nas_no_key" });
    await openPopup("?step=s2&tab=hex");

    expect(getOpenTab()).toBe("Hex");
    await screen.findByRole("group", { name: "Byte của message" });
    const ciphered = document.querySelectorAll<HTMLElement>(
      ".hex-digits [data-ciphered]",
    );
    expect([...ciphered].map((cell) => cell.dataset.offset)).toEqual(
      Array.from({ length: 8 }, (_, index) => String(40 + index)),
    );
  });

  it("given a ciphered message, then the tab Spec has no values", async () => {
    servePack({ ...BY_POSITION, reason: "nas_no_key" });
    await openPopup();
    await userEvent.click(screen.getByRole("tab", { name: "Spec" }));

    expect(await screen.findByRole("table")).toBeVisible();
    expect(screen.getByText(/không có message đọc được/)).toBeVisible();
    expect(screen.queryByText(/Cần xem lại/)).toBeNull();
  });

  it("given traffic without a frame, then the tab Decoded names the ends", async () => {
    const root = servePack({ ...BY_TIME, reason: "tls_no_secret" });
    const popup = await openPopup();

    expect(
      within(popup).getByText(/lưu lượng mã hoá giữa hai đầu eNB-A → MME-1/),
    ).toBeVisible();
    expect(popup).toHaveTextContent("không chỉ ra được record nào");
    expect(popup).not.toHaveTextContent("Tên server");
    expect(root.listPaths().join()).not.toContain(`/messages/${KEY}`);
  });

  it("shows what is known about each TLS connection", async () => {
    const ends = { client: "SMF-1", server: "NRF-1" };
    servePack({
      ...BY_TIME,
      reason: "tls_no_handshake",
      hidden_connections: [
        {
          ...ends,
          server_name: "nrf.example",
          version: "TLS 1.3",
          records: 12,
          size: 3456,
        },
        { ...ends, records: 1, size: 20 },
      ],
    });
    const popup = await openPopup();

    const [first, second] = within(popup).getAllByRole("listitem");
    expect(first).toHaveTextContent("SMF-1 → NRF-1");
    expect(first).toHaveTextContent("Tên servernrf.example");
    expect(first).toHaveTextContent("Phiên bản TLSTLS 1.3");
    expect(first).toHaveTextContent("12 record, 3456 byte");
    expect(second).toHaveTextContent("Tên servertrace không có");
  });
});
