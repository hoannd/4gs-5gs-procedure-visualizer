import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it } from "vitest";

import { ROUTES } from "../src/app/routes";
import type { IndexedPack } from "../src/schema/evidence-pack-1.gen";
import { usePreferences } from "../src/ui/preferences";
import { makeBindings, makeEvidenceIndex, makePack } from "./evidence";
import { makeDetail } from "./message-detail";
import { serveStaticRoot } from "./static-root";

const GOOD = "ep-000000000001-1";
const BAD = "ep-000000000002-1";
const REASON = "nas-eps.AttachReject:15";

function serve(packs: IndexedPack[]) {
  const failed = makeBindings(BAD);
  return serveStaticRoot({
    "evidence/index.json": makeEvidenceIndex(GOOD, packs),
    [`evidence/${GOOD}/bindings.json`]: makeBindings(GOOD),
    [`evidence/${GOOD}/messages/1532.0.json`]: makeDetail("1532.0"),
    [`evidence/${BAD}/bindings.json`]: {
      ...failed,
      bindings: [
        { ...failed.bindings[0], message_keys: ["77.0"] },
        {
          step: "4g/3a/main/s6",
          state: "NO_PACKET",
          message_keys: [],
          method: "typed",
          confidence: 0,
          reason: "absent",
        },
      ],
    },
    [`evidence/${BAD}/messages/77.0.json`]: makeDetail("77.0"),
  });
}

const TWO_PACKS = [
  makePack(BAD, { label: "Lab 2", outcome: `failure::${REASON}` }),
  makePack(GOOD, { label: "Lab 1" }),
];

function openPage(search = "") {
  const router = createMemoryRouter(ROUTES, {
    initialEntries: [`/s/4g/3a/main${search}`],
  });
  render(<RouterProvider router={router} />);
  return router;
}

const findPicker = () =>
  screen.findByRole<HTMLSelectElement>("combobox", { name: "Chọn bằng chứng" });
const listOptions = (picker: HTMLElement) =>
  within(picker)
    .getAllByRole("option")
    .map((item) => item.textContent);

beforeEach(() => {
  usePreferences.setState(usePreferences.getInitialState(), true);
});

describe("Choice of a pack", () => {
  it("given two packs, then the default is first and each tells its outcome", async () => {
    serve(TWO_PACKS);
    openPage();

    expect(listOptions(await findPicker())).toEqual([
      "Lab 1 – thành công (mặc định)",
      `Lab 2 – thất bại: ${REASON}`,
    ]);
    expect(screen.queryByText(/kết thúc thất bại/)).toBeNull();
  });

  it("given an open message, when the pack changes, then the arrows and the popup change and the step stays", async () => {
    serve(TWO_PACKS);
    const router = openPage("?step=s2&tab=decoded&ie=0.0");
    const popup = await screen.findByRole("dialog");
    await within(popup).findByText(/Frame 1532/);
    const picker = await findPicker();

    await userEvent.selectOptions(picker, BAD);

    expect(await within(popup).findByText(/Frame 77/)).toBeVisible();
    expect(router.state.location.search).toBe(
      `?step=s2&tab=decoded&pack=${BAD}`,
    );
    expect(
      screen.getByRole("link", { name: /^6.*Không có gói$/ }),
    ).toBeVisible();
    expect(screen.getByText(/kết thúc thất bại/)).toHaveTextContent(REASON);
    // The same element, so a person keeps the focus and the place.
    expect(picker).toBeInTheDocument();
    expect(picker).toHaveFocus();

    await userEvent.selectOptions(picker, GOOD);

    expect(await within(popup).findByText(/Frame 1532/)).toBeVisible();
    expect(router.state.location.search).toBe("?step=s2&tab=decoded");
    expect(screen.queryByText(/kết thúc thất bại/)).toBeNull();
  });

  it("given a link with a pack, when a step is chosen, then the link keeps the pack", async () => {
    serve(TWO_PACKS);
    const router = openPage(`?pack=${BAD}`);

    expect(await findPicker()).toHaveValue(BAD);
    await userEvent.click(screen.getByRole("link", { name: /^2/ }));

    expect(router.state.location.search).toBe(`?pack=${BAD}&step=s2`);
    await waitFor(() => {
      expect(screen.getByRole("dialog")).toHaveTextContent("Frame 77");
    });
  });

  it("given a timeout, then the notice tells that no answer came", async () => {
    serve([
      makePack(BAD, { outcome: "timeout::no-response:gtpv2.X" }),
      makePack(GOOD),
    ]);
    openPage(`?pack=${BAD}`);

    expect(
      await screen.findByText(/hết giờ chờ một trả lời/),
    ).toHaveTextContent("no-response:gtpv2.X");
  });

  it.each([
    ["one pack", [makePack(GOOD)]],
    ["a raw pack", [makePack(GOOD), makePack(BAD, { privacy_profile: "raw" })]],
    [
      "an older pack",
      [makePack(GOOD), makePack(BAD, { status: "superseded" })],
    ],
  ])("given %s, then there is nothing to choose", async (_name, packs) => {
    serve(packs);
    openPage();

    await screen.findByText(`Bằng chứng: ${GOOD}`);

    expect(screen.queryByRole("combobox", { name: /bằng chứng/ })).toBeNull();
  });

  it("given a link to an older pack, then the picker leads to the default one", async () => {
    serve([makePack(GOOD), makePack(BAD, { status: "superseded" })]);
    openPage(`?pack=${BAD}`);

    expect(listOptions(await findPicker())).toEqual([
      `${GOOD} – thành công (mặc định)`,
      `${BAD} – thành công (bản cũ)`,
    ]);
  });

  it("given two packs with one label, then the ids tell them apart", async () => {
    serve([
      makePack(GOOD, { label: "Lab" }),
      makePack(BAD, { label: "Lab", outcome: "incomplete::trace-end" }),
    ]);
    openPage();

    expect(listOptions(await findPicker())).toEqual([
      `Lab – thành công (${GOOD}, mặc định)`,
      `Lab – chưa hoàn chỉnh: trace-end (${BAD})`,
    ]);
  });
});
