import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { openAddress } from "../src/data/open-address";
import type { BindingSetView, PackLine } from "../src/schema/api.gen";
import { makeBindings } from "./evidence";
import { makeDetail } from "./message-detail";
import {
  INSTANCE_ID,
  makeBindingSet,
  makeInstance,
  makeInstancePage,
  makePackLine,
  makeRun,
  makeSubmittedSet,
  MANIFEST_ID,
  PACK_ID,
  TIMELINE,
  UE_ID,
} from "./review-answers";
import { readContentRev } from "./static-root";
import { makeJob } from "./studio-answers";
import { type Answers, openStudio } from "./studio-page";

vi.mock("../src/data/open-address");

const MANIFEST_PATH = `/studio/manifests/${MANIFEST_ID}`;
const API_MANIFEST = `/api/v1/manifests/${MANIFEST_ID}`;
const INSTANCE_PATH = `${MANIFEST_PATH}/instances/${INSTANCE_ID}`;
const REVIEWER = ["reviewer"];
const EMPTY = { items: [], next_cursor: null };

const MANIFEST_ANSWERS: Answers = {
  [`GET ${API_MANIFEST}/instances`]: makeInstancePage(),
  [`GET ${API_MANIFEST}/detections`]: {
    items: [
      makeRun(),
      makeRun({
        detection_rev: "dt-old",
        detected_at: null,
        is_current: false,
      }),
    ],
    next_cursor: null,
  },
  [`GET ${API_MANIFEST}/ues`]: {
    ...EMPTY,
    correlation: { quality: { correlation_conflicts: 0, orphan_messages: 0 } },
  },
  "GET /api/v1/packs": EMPTY,
};

const INSTANCE_ANSWERS: Answers = {
  ...MANIFEST_ANSWERS,
  [`GET /api/v1/instances/${INSTANCE_ID}`]: makeInstance({
    alternatives: [{ variant_key: "4g/3b", score: 0.6 }],
  }),
  [`GET /api/v1/ues/${UE_ID}/timeline`]: TIMELINE,
};

/** Open the bindings of the instance, with the packs that they gave. */
async function openBindings(
  set: BindingSetView,
  options: { packs?: PackLine[]; roles?: string[]; answers?: Answers } = {},
) {
  const { packs = [], roles = REVIEWER, answers = {} } = options;
  const id = encodeURIComponent(set.binding_set_id);
  return openStudio(
    `/studio/bindingsets/${id}`,
    {
      [`GET /api/v1/bindingsets/${id}`]: set,
      "GET /api/v1/packs": { items: packs, next_cursor: null },
      [`GET ${API_MANIFEST}/messages/1540.0`]: makeDetail("1540.0"),
      ...answers,
    },
    roles,
  );
}

async function openPack(
  line: PackLine,
  options: { roles?: string[]; answers?: Answers } = {},
) {
  const { roles = REVIEWER, answers = {} } = options;
  return openStudio(
    `/studio/packs/${PACK_ID}`,
    {
      [`GET /api/v1/packs/${PACK_ID}`]: line,
      [`GET /api/v1/evidence/${PACK_ID}/pack.json`]: { pack_id: PACK_ID },
      [`GET /api/v1/evidence/${PACK_ID}/bindings.json`]: makeBindings(PACK_ID),
      ...answers,
    },
    roles,
  );
}

async function markAllChecks() {
  const form = await screen.findByRole("region", { name: "Danh sách kiểm" });
  const labels = [
    "Biến thể đúng với trace",
    "Đã xem các bước có căn cứ yếu",
    "Vai của các node đúng",
    "Lý do của các bước không có gói hợp lý",
    "Thuật toán NAS đúng",
    "Chú thích đúng",
    "Chế độ riêng tư đúng",
    "Kết cục đúng",
  ];
  for (const name of labels) {
    await userEvent.click(within(form).getByRole("checkbox", { name }));
  }
}

/** Open the message of the step with weak grounds, then mark the step. */
async function confirmWeakStep() {
  const step = "6 UE Context Release Command";
  const form = screen.getByRole("region", { name: "Danh sách kiểm" });
  await userEvent.click(within(form).getByRole("link", { name: step }));
  const popup = await screen.findByRole("dialog");
  await userEvent.click(within(popup).getByRole("button", { name: "Đóng" }));
  await userEvent.click(
    within(form).getByRole("checkbox", { name: `Đã xem bước ${step}` }),
  );
}

beforeEach(() => {
  vi.mocked(openAddress).mockReset();
  sessionStorage.clear();
});

describe("Start of Studio", () => {
  it("given a person who only reviews, when Studio opens, then the waiting sets come first", async () => {
    const set = makeSubmittedSet("c1");
    await openStudio(
      "/studio",
      {
        "GET /api/v1/bindingsets": {
          items: [
            {
              binding_set_id: set.binding_set_id,
              variant_key: "4g/3a",
              outcome: "success::normal",
              review: set.review,
              steps_to_confirm: 1,
            },
          ],
          next_cursor: null,
        },
      },
      REVIEWER,
    );

    const table = await screen.findByRole("table", { name: "Chờ duyệt" });
    expect(within(table).getByRole("link", { name: "4g/3a" })).toHaveAttribute(
      "href",
      `/studio/bindingsets/${encodeURIComponent(set.binding_set_id)}`,
    );
    expect(within(table).getByText("minh")).toBeVisible();
    expect(screen.queryByRole("link", { name: "Trace" })).toBeNull();
  });
});

describe("Page of a manifest", () => {
  it("given the way from the decoding, when it opens, then it goes to the proposed instance", async () => {
    await openStudio(`${MANIFEST_PATH}?open=best`, INSTANCE_ANSWERS);

    expect(await screen.findByText("First Message")).toBeVisible();
    expect(window.location.pathname).toBe(INSTANCE_PATH);
  });

  it("given a trace of many cases, when it opens, then the list stays", async () => {
    await openStudio(`${MANIFEST_PATH}?open=best`, {
      ...MANIFEST_ANSWERS,
      [`GET ${API_MANIFEST}/instances`]: makeInstancePage({ proposed: null }),
    });

    expect(
      await screen.findByRole("table", { name: "Procedure Instance" }),
    ).toBeVisible();
  });

  it("given the filters, when a person changes them, then the API gets them", async () => {
    const { findQuery } = await openStudio(MANIFEST_PATH, MANIFEST_ANSWERS);
    const path = `GET ${API_MANIFEST}/instances`;
    await screen.findByRole("table", { name: "Procedure Instance" });
    const first = findQuery(path);

    await userEvent.selectOptions(screen.getByLabelText("Kết cục"), "failure");
    await userEvent.click(screen.getByLabelText("Hiện cả mức Ứng viên"));

    await vi.waitFor(() => {
      expect(findQuery(path).get("min_confidence")).toBe("0");
    });
    expect(findQuery(path).get("outcome")).toBe("failure");
    // Candidates stay away until a person asks for them.
    expect(Number(first.get("min_confidence"))).toBeGreaterThan(0);
  });

  it("given an older run, when a person opens it, then the lists come from it", async () => {
    const { findQuery } = await openStudio(MANIFEST_PATH, MANIFEST_ANSWERS);

    await userEvent.click(
      await screen.findByRole("link", { name: "Xem lần này" }),
    );

    await vi.waitFor(() => {
      expect(findQuery(`GET ${API_MANIFEST}/instances`).get("detection")).toBe(
        "dt-old",
      );
    });
    // This run comes from before PSIM kept the time.
    expect(screen.getByText("không rõ")).toBeVisible();
  });

  it("given a reviewer, when it opens, then there is no new detection", async () => {
    await openStudio(MANIFEST_PATH, MANIFEST_ANSWERS, REVIEWER);

    await screen.findByRole("table", { name: "Các lần phát hiện" });
    expect(screen.queryByRole("button", { name: "Phát hiện lại" })).toBeNull();
  });
});

describe("Page of a UE", () => {
  it("given two messages, when a person makes an instance of them, then its time holds both", async () => {
    const { findBody } = await openStudio(`${MANIFEST_PATH}/ues/${UE_ID}`, {
      ...INSTANCE_ANSWERS,
      "POST /api/v1/instances": makeInstance(),
    });
    const press = async (name: string) =>
      userEvent.click(await screen.findByRole("button", { name }));
    await userEvent.click(await screen.findByText("Tạo instance bằng tay"));
    await userEvent.selectOptions(screen.getByLabelText("Biến thể"), "4g/3a");
    await press("Lấy frame 1540.0 làm message đầu");
    await press("Lấy frame 1532.0 làm message cuối");
    expect(screen.getByText(/phải đứng sau message đầu/)).toBeVisible();
    expect(screen.getByRole("button", { name: "Tạo instance" })).toBeDisabled();

    await press("Lấy frame 1532.0 làm message đầu");
    await press("Lấy frame 1540.0 làm message cuối");
    await press("Tạo instance");

    await vi.waitFor(() => {
      expect(window.location.pathname).toBe(INSTANCE_PATH);
    });
    const body = findBody("POST /api/v1/instances") as {
      t_start: number;
      t_end: number;
    };
    const [first, last] = TIMELINE.items.map(({ message }) => message.ts);
    expect(body.t_start).toBeLessThanOrEqual(first ?? 0);
    expect(body.t_end).toBeGreaterThanOrEqual(last ?? Infinity);
  });
});

describe("Page of an instance", () => {
  it("given its variant, when a person binds it, then a link to the bindings follows", async () => {
    await openStudio(INSTANCE_PATH, {
      ...INSTANCE_ANSWERS,
      [`POST /api/v1/instances/${INSTANCE_ID}/bindings`]: makeJob(7, "bind"),
      "GET /api/v1/jobs/7": makeJob(7, "bind", {
        result: `${INSTANCE_ID}@c1`,
        next_job_id: 8,
      }),
      "GET /api/v1/jobs/8": makeJob(8, "detail"),
    });

    await userEvent.click(await screen.findByRole("button", { name: "Gán" }));

    expect(
      await screen.findByRole("link", { name: "Xem các binding" }),
    ).toHaveAttribute(
      "href",
      `/studio/bindingsets/${encodeURIComponent(`${INSTANCE_ID}@c1`)}`,
    );
  });

  it("given a variant that the content does not have, when a person chooses it, then the binding is closed", async () => {
    await openStudio(INSTANCE_PATH, INSTANCE_ANSWERS);

    await userEvent.selectOptions(
      await screen.findByLabelText("Biến thể để gán"),
      "4g/3b",
    );

    expect(await screen.findByText(/không có biến thể này/)).toBeVisible();
    expect(screen.getByRole("button", { name: "Gán" })).toBeDisabled();
  });

  it("given another variant, when a person binds it, then PSIM makes an instance by hand first", async () => {
    const manualId = "pi-0000000000cc-m1";
    const { findBody, server } = await openStudio(INSTANCE_PATH, {
      ...INSTANCE_ANSWERS,
      [`GET /api/v1/instances/${INSTANCE_ID}`]: makeInstance({
        variant_key: "4g/3b",
        alternatives: [{ variant_key: "4g/3a", score: 0.6 }],
      }),
      "POST /api/v1/instances": makeInstance({ instance_id: manualId }),
      [`GET /api/v1/instances/${manualId}`]: makeInstance({
        instance_id: manualId,
        origin: "manual",
      }),
      [`POST /api/v1/instances/${manualId}/bindings`]: makeJob(7, "bind"),
      "GET /api/v1/jobs/7": makeJob(7, "bind"),
    });

    await userEvent.selectOptions(
      await screen.findByLabelText("Biến thể để gán"),
      "4g/3a",
    );
    await userEvent.click(screen.getByRole("button", { name: "Gán" }));

    await vi.waitFor(() => {
      expect(window.location.pathname).toBe(
        `${MANIFEST_PATH}/instances/${manualId}`,
      );
    });
    expect(findBody("POST /api/v1/instances")).toMatchObject({
      ue_id: UE_ID,
      variant_key: "4g/3a",
      outcome: "success::normal",
    });
    expect(server.listSent()).not.toContain(
      `POST /api/v1/instances/${INSTANCE_ID}/bindings`,
    );
  });
});

describe("Review of a binding set", () => {
  it("given bindings, when the custodian submits them, then they wait for the reviewer", async () => {
    const rev = await readContentRev();
    const set = makeBindingSet(rev);
    const id = encodeURIComponent(set.binding_set_id);
    await openBindings(set, {
      roles: ["trace_custodian"],
      answers: {
        [`POST /api/v1/bindingsets/${id}/submit`]: makeSubmittedSet(rev),
      },
    });

    await userEvent.click(
      await screen.findByRole("button", { name: "Gửi duyệt" }),
    );

    expect(
      await screen.findByText("Bộ binding này đang chờ Reviewer."),
    ).toBeVisible();
    expect(screen.queryByRole("button", { name: "Phê duyệt" })).toBeNull();
  });

  it("given a step with weak grounds, when nobody opened it, then no mark and no approval", async () => {
    await openBindings(makeSubmittedSet(await readContentRev()));

    await markAllChecks();

    expect(
      screen.getByRole("checkbox", { name: /^Đã xem bước/ }),
    ).toBeDisabled();
    expect(screen.getByRole("button", { name: "Phê duyệt" })).toBeDisabled();
    expect(screen.getByText("Còn 1 dòng chưa đánh dấu.")).toBeVisible();
  });

  it("given all marks, when the reviewer approves, then the API gets them", async () => {
    const set = makeSubmittedSet(await readContentRev());
    const id = encodeURIComponent(set.binding_set_id);
    const path = `POST /api/v1/bindingsets/${id}/approve`;
    const { findBody } = await openBindings(set, {
      answers: {
        [path]: makeJob(9, "publish"),
        "GET /api/v1/jobs/9": makeJob(9, "publish"),
      },
    });

    await markAllChecks();
    await confirmWeakStep();
    await userEvent.click(screen.getByRole("button", { name: "Phê duyệt" }));

    await vi.waitFor(() => {
      expect(findBody(path)).toEqual({
        checks: [
          "variant",
          "weak_bindings",
          "roles",
          "missing_packets",
          "nas_algorithms",
          "annotations",
          "privacy_profile",
          "outcome",
        ],
        confirmed_steps: ["4g/3a/main/s6"],
        privacy_profile: "pseudonymized",
      });
    });
  });

  it("given a raw pack, when the reason is absent, then no approval", async () => {
    await openBindings(makeSubmittedSet(await readContentRev()));
    await markAllChecks();
    await confirmWeakStep();
    const approve = screen.getByRole("button", { name: "Phê duyệt" });
    expect(approve).toBeEnabled();

    await userEvent.click(screen.getByLabelText("Giữ giá trị thật"));
    expect(approve).toBeDisabled();
    await userEvent.type(
      screen.getByLabelText("Lý do giữ giá trị thật"),
      "a case for the vendor",
    );

    expect(approve).toBeEnabled();
  });

  it.each([
    ["u1", 1],
    ["u2", 0],
  ])(
    "given a set of %s, when u1 reviews it, then %i notice of a self approval",
    async (subject, count) => {
      const rev = await readContentRev();
      await openBindings(makeSubmittedSet(rev, { subject, name: "minh" }));

      await screen.findByRole("region", { name: "Danh sách kiểm" });
      expect(screen.queryAllByText(/do chính mình chuẩn bị/)).toHaveLength(
        count,
      );
    },
  );

  it("given a return, when the comment is absent, then the button is closed", async () => {
    const set = makeSubmittedSet(await readContentRev());
    const id = encodeURIComponent(set.binding_set_id);
    const path = `POST /api/v1/bindingsets/${id}/return`;
    const { findBody } = await openBindings(set, {
      answers: {
        [path]: makeJob(9, "publish"),
        "GET /api/v1/jobs/9": makeJob(9, "publish"),
      },
    });
    const button = await screen.findByRole("button", { name: "Trả lại" });
    expect(button).toBeDisabled();

    await userEvent.type(
      screen.getByLabelText("Nhận xét cho người chuẩn bị"),
      "wrong start",
    );
    await userEvent.click(button);

    await vi.waitFor(() => {
      expect(findBody(path)).toEqual({ comment: "wrong start" });
    });
  });

  it("given an approved pack, when nobody published it, then a return tells that it closes the pack", async () => {
    const rev = await readContentRev();
    const set = makeSubmittedSet(rev);
    if (set.review) set.review.state = "approved";
    await openBindings(set, { packs: [makePackLine(rev)] });

    expect(await screen.findByRole("link", { name: PACK_ID })).toBeVisible();
    expect(screen.getByText(/pack đã đóng .* bị gỡ/)).toBeVisible();
  });
});

describe("Page of a pack", () => {
  it("given an approved pack, when the reviewer publishes it, then the label goes along", async () => {
    const path = `POST /api/v1/packs/${PACK_ID}/publish`;
    const { findBody } = await openPack(makePackLine(await readContentRev()), {
      answers: {
        [path]: makeJob(9, "publish"),
        "GET /api/v1/jobs/9": makeJob(9, "publish"),
      },
    });

    await userEvent.type(await screen.findByLabelText("Nhãn"), " lab ");
    await userEvent.click(screen.getByRole("button", { name: "Xuất bản" }));

    await vi.waitFor(() => {
      expect(findBody(path)).toEqual({ label: "lab", make_default: false });
    });
  });

  it("given a raw pack, when it opens, then its opening is on record before its bindings, and nobody can publish it", async () => {
    const rev = await readContentRev();
    const { server } = await openPack(
      makePackLine(rev, { privacy_profile: "raw" }),
    );

    expect(await screen.findByText(/Lần mở này được ghi/)).toBeVisible();
    await screen.findByText(`Bằng chứng: ${PACK_ID}`);
    const files = server
      .listSent()
      .filter((path) => path.includes("/evidence/"));
    expect(files).toEqual([
      `GET /api/v1/evidence/${PACK_ID}/pack.json`,
      `GET /api/v1/evidence/${PACK_ID}/bindings.json`,
    ]);
    expect(screen.queryByRole("button", { name: "Xuất bản" })).toBeNull();
  });

  it("given a withdrawn pack, when it opens, then no file of it is read", async () => {
    const rev = await readContentRev();
    const { server } = await openPack(
      makePackLine(rev, { status: "withdrawn" }),
    );

    expect(await screen.findByText(/Pack này đã gỡ/)).toBeVisible();
    expect(server.listSent().join(" ")).not.toContain("/evidence/");
  });

  it("given a published pack, when a custodian opens it, then there is no decision", async () => {
    const rev = await readContentRev();
    await openPack(makePackLine(rev, { status: "published" }), {
      roles: ["trace_custodian"],
    });

    await screen.findByText(`Bằng chứng: ${PACK_ID}`);
    expect(screen.queryByText("Gỡ pack")).toBeNull();
  });
});
