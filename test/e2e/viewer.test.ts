import { readFile } from "node:fs/promises";

import { expect, type Locator, type Page, test } from "@playwright/test";

/** The steps of the two default packs that have a packet, by their protocol. */
const VARIANTS = [
  {
    path: "/s/4g/3a/main",
    protocols: ["s1ap", "gtpv2", "gtpv2", "s1ap", "s1ap"],
  },
  {
    path: "/s/5g/3a/main",
    protocols: ["ngap", "sbi", "pfcp", "pfcp", "sbi", "ngap", "ngap"],
  },
];
const FIRST_STEP = "/s/4g/3a/main?step=s2";

/** The panel of the open case on Home. */
function getCase(page: Page) {
  return page.getByRole("region", { name: /^Case/ });
}

function getPopup(page: Page) {
  return page.getByRole("dialog");
}

for (const { path, protocols } of VARIANTS) {
  test(`given ${path} when a message is clicked then three tabs open`, async ({
    page,
  }) => {
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(path);
    const steps = page.locator('.diagram-step[data-state="BOUND"] a');
    await expect(steps).toHaveCount(protocols.length);
    const popup = getPopup(page);

    for (const [index, protocol] of protocols.entries()) {
      await test.step(`packet ${String(index + 1)}, ${protocol}`, async () => {
        const step = steps.nth(index);
        const number = (await step.getAttribute("aria-label"))?.split(",")[0];
        const spec = page.waitForResponse(
          (response) =>
            response.url().includes("/static/spec/") &&
            response.url().includes(`/${protocol}.`),
        );
        await step.click();
        expect((await spec).ok()).toBe(true);
        await expect(popup.getByRole("heading").first()).toHaveText(
          new RegExp(`^${number ?? ""} `),
        );

        await popup.getByRole("tab", { name: "Decoded" }).click();
        await expect(popup.getByRole("treeitem").nth(2)).toBeVisible();
        await popup.getByRole("tab", { name: "Hex" }).click();
        await expect(popup.locator("[data-pdu]").first()).toBeVisible();
        await popup.getByRole("tab", { name: "Spec" }).click();
        await expect(popup.getByRole("rowheader").first()).toBeVisible();
        await expect(popup.getByRole("alert")).toHaveCount(0);
      });
    }
    expect(errors).toEqual([]);
  });
}

test("given a node when it is chosen then the bytes show it, and back", async ({
  page,
}) => {
  await page.goto(FIRST_STEP);
  const popup = getPopup(page);
  await popup.getByRole("searchbox").fill("user-inactivity");
  await popup.getByRole("treeitem", { name: /user-inactivity/ }).click();
  await popup.getByRole("tab", { name: "Hex" }).click();

  const selected = popup.locator(".hex-digits [data-selected]");
  await expect(selected).toHaveCount(1);
  const cause = await selected.getAttribute("data-offset");
  await expect(popup.locator(".hex-path")).toContainText("user-inactivity");

  await popup.locator('.hex-digits [data-offset="0"]').click();
  await expect(popup.locator(".hex-path")).not.toContainText("user-inactivity");
  await popup.locator(`.hex-digits [data-offset="${cause ?? ""}"]`).click();
  await expect(popup.locator(".hex-path")).toContainText("Cause");
  await popup.getByRole("tab", { name: "Decoded" }).click();
  await expect(
    popup.getByRole("treeitem", { selected: true }),
  ).toBeInViewport();
});

test("given a link to a node when it opens then the node is chosen", async ({
  page,
}) => {
  await page.goto(`${FIRST_STEP}&tab=hex&ie=0.0`);

  await expect(
    getPopup(page).locator(".hex-digits [data-selected]").first(),
  ).toBeVisible();
});

test("given the keyboard when the popup closes then the step has focus", async ({
  page,
}) => {
  await page.goto("/s/5g/3a/main");
  const step = page.locator('[data-step="s4"] a');
  await step.focus();
  await page.keyboard.press("Enter");
  await expect(getPopup(page).getByRole("heading").first()).toBeFocused();

  await page.keyboard.press("Escape");

  await expect(getPopup(page)).toHaveCount(0);
  await expect(step).toBeFocused();
  await expect(page).toHaveURL(/\/main$/);
});

test("given a step without a packet then only the tab Spec opens", async ({
  page,
}) => {
  await page.goto("/s/5g/3a/main");
  await page.locator('.diagram-step[data-state="NO_PACKET"] a').click();

  const popup = getPopup(page);
  await expect(popup.getByRole("rowheader").first()).toBeVisible();
  await expect(popup.getByRole("tab", { name: "Decoded" })).toBeDisabled();
  await expect(popup.getByRole("tab", { name: "Hex" })).toBeDisabled();
});

/** Table E4-6: the code, the sentence, and how S7 gives it. */
const NO_PACKET = { state: "NO_PACKET", method: "none" };
const BY_POSITION = { state: "CIPHERED", method: "positional" };
const BY_TIME = { state: "CIPHERED", method: "window" };
const REASONS = [
  {
    reason: "not_observable:Uu",
    binding: NO_PACKET,
    sentence: "Message đi trên giao diện vô tuyến; trace mạng lõi không có nó",
  },
  {
    reason: "interface_missing:S1-MME",
    binding: NO_PACKET,
    sentence: "Trace này không bắt giao diện đó",
  },
  {
    reason: "not_found",
    binding: NO_PACKET,
    sentence: "Trace có giao diện này, nhưng không tìm thấy message của bước",
  },
  {
    reason: "same_node",
    binding: NO_PACKET,
    sentence: "Hai chức năng nằm trên cùng một node; message không đi ra mạng",
  },
  {
    reason: "ciphered_not_assigned",
    binding: NO_PACKET,
    sentence:
      "Có message mã hoá ở khoảng này, nhưng không rõ message nào là của bước",
  },
  {
    reason: "role_conflict:mme",
    binding: NO_PACKET,
    sentence:
      "Có message đúng loại, nhưng ở một node khác với node của lifeline MME",
  },
  {
    reason: "nas_no_key",
    binding: BY_POSITION,
    sentence: "Message NAS bị mã hoá, và không có key cho ngữ cảnh này",
  },
  {
    reason: "nas_verify_failed",
    binding: BY_POSITION,
    sentence: "Có key, nhưng kết quả giải mã không qua được phép kiểm",
  },
  {
    reason: "nas_fragmented",
    binding: BY_POSITION,
    sentence: "Message NAS nằm trên nhiều frame; chưa hỗ trợ giải mã",
  },
  {
    reason: "nas_no_context",
    binding: BY_POSITION,
    sentence:
      "Message NAS bị mã hoá, và trace không cho biết ngữ cảnh bảo mật của nó",
  },
  {
    reason: "nas_partly_ciphered",
    binding: BY_POSITION,
    sentence: "Một phần của message NAS bị mã hoá; chưa hỗ trợ đọc phần đó",
  },
  {
    reason: "tls_no_secret",
    binding: BY_TIME,
    sentence: "Kết nối TLS không có secret trong key log",
  },
  {
    reason: "tls_no_handshake",
    binding: BY_TIME,
    sentence: "Trace không có phần đầu của kết nối TLS",
  },
  {
    reason: "tls_no_client_hello",
    binding: BY_TIME,
    sentence: "Trace có phần mở kết nối, nhưng thiếu Client Hello của TLS",
  },
  {
    reason: "tls_verify_failed",
    binding: BY_TIME,
    sentence: "Có secret, nhưng không đọc được message của kết nối TLS",
  },
];

for (const { reason, binding, sentence } of REASONS) {
  test(`given the reason ${reason} when the step opens then its sentence and its tab show`, async ({
    page,
  }) => {
    // The lab traces have only some of the reasons, so a real pack changes.
    await page.route("**/static/evidence/*/bindings.json", async (route) => {
      const response = await route.fetch();
      const document = await response.json();
      const step = document.bindings.find(
        (item: { step: string }) => item.step === "4g/3a/main/s2",
      );
      if (step) {
        Object.assign(step, binding, { reason });
        if (binding !== BY_POSITION) {
          step.message_keys = [];
        }
      }
      await route.fulfill({ response, json: document });
    });
    await page.goto("/s/4g/3a/main");
    await page.locator('[data-step="s2"] a').click();

    const popup = getPopup(page);
    await expect(popup.getByText(sentence, { exact: true })).toBeVisible();
    await expect(popup.getByRole("tab", { selected: true })).toHaveText(
      binding === NO_PACKET ? "Spec" : "Decoded",
    );
    await expect(
      binding === NO_PACKET
        ? popup.getByRole("rowheader").first()
        : binding === BY_POSITION
          ? popup.getByRole("treeitem").first()
          : popup.getByText(/lưu lượng mã hoá giữa hai đầu/),
    ).toBeVisible();
    await expect(popup.getByRole("alert")).toHaveCount(0);
  });
}

test("given no published trace when a step opens then the popup says so", async ({
  page,
}) => {
  await page.goto("/s/4g/11a/session");
  await page.locator('[data-step="s3"] a').click();

  const popup = getPopup(page);
  await expect(
    popup.getByText("Biến thể này chưa có trace được xuất bản"),
  ).toBeVisible();
  await expect(popup.getByRole("tab", { selected: true })).toHaveText("Spec");
});

test("given a variant that never reaches the core then the page does not promise a trace", async ({
  page,
}) => {
  await page.goto("/s/4g/7a/main");

  await expect(page.locator(".evidence")).toContainText(
    "không trace nào có nó",
  );
});

test("given a ciphered NAS message of the lab when its step opens then the popup shows what can be read", async ({
  page,
}) => {
  // S8 made these files from a trace whose NAS has no key.
  const details = new URL(
    "../golden/long/4g/nas-ciphered/expected/message-detail/",
    import.meta.url,
  );
  await page.route(/\/messages\/170\.[01]\.json$/, async (route) => {
    const name = new URL(route.request().url()).pathname.split("/").at(-1);
    await route.fulfill({
      contentType: "application/json",
      body: await readFile(new URL(name ?? "", details), "utf8"),
    });
  });
  await page.route("**/static/evidence/*/bindings.json", async (route) => {
    const response = await route.fetch();
    const document = await response.json();
    const step = document.bindings.find(
      (item: { step: string }) => item.step === "4g/1a/security/s9",
    );
    if (step) {
      Object.assign(step, BY_POSITION, {
        message_keys: ["170.1"],
        reason: "nas_no_key",
      });
    }
    await route.fulfill({ response, json: document });
  });
  await page.goto("/s/4g/1a/security?step=s9");

  const popup = getPopup(page);
  const reason = popup.getByText(/không có key cho ngữ cảnh này/);
  await expect(reason).toBeVisible();
  await expect(popup.getByText(/được gán theo vị trí/)).toBeVisible();
  await expect(popup.getByRole("tab", { selected: true })).toHaveText(
    "Decoded",
  );
  await expect(
    popup.getByRole("treeitem", { name: /Sequence number/ }),
  ).toBeVisible();
  await popup.getByRole("tab", { name: "Spec" }).click();
  await expect(popup.getByRole("rowheader").first()).toBeVisible();
  await expect(popup.getByText(/không có message đọc được/)).toBeVisible();

  // The message around it can be read completely.
  await popup.getByRole("navigation").getByRole("button").last().click();
  await expect(popup.locator(".popup-facts")).toContainText("s1ap");
  await expect(reason).toHaveCount(0);
  await expect(popup.getByRole("alert")).toHaveCount(0);
});

test("given a narrow window then the popup keeps the focus inside", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 800 });
  await page.goto(FIRST_STEP);
  const popup = getPopup(page);
  await expect(popup.getByRole("treeitem").first()).toBeVisible();
  expect(await popup.evaluate((element) => element.matches(":modal"))).toBe(
    true,
  );
  expect((await popup.boundingBox())?.width).toBe(390);

  await popup.getByRole("button", { name: "Đóng" }).click();
  await expect(popup).toHaveCount(0);
  await expect(page.locator('[data-step="s2"] a')).toBeFocused();
});

test("given the divider when it is dragged then the popup is wider", async ({
  page,
}) => {
  await page.goto(FIRST_STEP);
  const popup = getPopup(page);
  await expect(popup).toBeVisible();
  const before = (await popup.boundingBox())?.width ?? 0;
  const line = await page.getByRole("separator").boundingBox();

  await page.mouse.move((line?.x ?? 0) + 5, 300);
  await page.mouse.down();
  await page.mouse.move((line?.x ?? 0) - 95, 300);
  await page.mouse.up();

  await expect
    .poll(async () => (await popup.boundingBox())?.width ?? 0)
    .toBeGreaterThan(before + 80);
});

/** The place of a point of the drawing on the page, by the first step. */
async function getDrawingBox(page: Page) {
  const box = await page.locator(".diagram-body").boundingBox();
  if (!box) {
    throw new Error("the page has no diagram");
  }
  return box;
}

for (const { path, protocols } of VARIANTS) {
  test(`given ${path} when only the keyboard is used then all steps open`, async ({
    page,
  }) => {
    await page.goto(path);
    const steps = page.locator(".diagram-step:has(a)");
    await expect(steps.first()).toBeVisible();
    const kinds = await steps.evaluateAll((elements) =>
      elements.map((element) => element.getAttribute("data-kind")),
    );
    const popup = getPopup(page);
    const title = popup.getByRole("heading").first();
    // The key Tab reaches the diagram from the start of the page.
    const diagram = page.locator(".diagram");
    for (let count = 0; count < 40; count += 1) {
      await page.keyboard.press("Tab");
      if (await diagram.evaluate((item) => item === document.activeElement)) {
        break;
      }
    }
    await expect(diagram).toBeFocused();

    let packets = 0;
    for (const [index, kind] of kinds.entries()) {
      await page.keyboard.press("ArrowDown");
      const step = steps.nth(index);
      await expect(step).toHaveAttribute("data-selected", "true");
      await expect(step.locator("a")).toBeFocused();
      await expect(step.locator(".step-area")).toBeInViewport({ ratio: 0.5 });
      await expect(popup).toHaveCount(kind === "message" ? 1 : 0);
      if (kind !== "message") {
        continue;
      }
      await expect(
        popup.getByRole("treeitem").or(popup.getByRole("rowheader")).first(),
      ).toBeVisible();
      await expect(step.locator("a")).toBeFocused();
      if ((await step.getAttribute("data-state")) === "BOUND") {
        await expect(popup.getByRole("treeitem").first()).toBeVisible();
        packets += 1;
      }
    }
    expect(packets).toBe(protocols.length);

    await page.keyboard.press("Home");
    await expect(steps.first()).toHaveAttribute("data-selected", "true");
    const firstMessage = kinds.indexOf("message");
    for (let count = 0; count < firstMessage; count += 1) {
      await page.keyboard.press("ArrowDown");
    }
    await expect(popup).toBeVisible();
    await page.keyboard.press("Enter");
    await expect(title).toBeFocused();
    await page.keyboard.press("Escape");
    await expect(popup).toHaveCount(0);
    await expect(steps.nth(firstMessage).locator("a")).toBeFocused();
  });
}

test("given fast keys when they are pressed then no step is lost", async ({
  page,
}) => {
  await page.goto("/s/5g/3a/main");
  const diagram = page.locator(".diagram");
  await diagram.focus();
  // All events come before the page can draw the first step.
  await diagram.evaluate((element) => {
    for (let count = 0; count < 5; count += 1) {
      element.dispatchEvent(
        new KeyboardEvent("keydown", { key: "ArrowDown", bubbles: true }),
      );
    }
  });

  await expect(page.locator(".diagram-step:has(a)").nth(4)).toHaveAttribute(
    "data-selected",
    "true",
  );
});

test("given a narrow window when the arrows are used then the popup goes on", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 800 });
  await page.goto("/s/5g/3a/main");
  const steps = page.locator(".diagram-step:has(a)");
  await expect(steps.first()).toBeVisible();
  const kinds = await steps.evaluateAll((elements) =>
    elements.map((element) => element.getAttribute("data-kind")),
  );
  await page.locator(".diagram").focus();
  const title = getPopup(page).getByRole("heading").first();

  for (const [index, kind] of kinds.entries()) {
    await page.keyboard.press("ArrowDown");
    await expect(steps.nth(index)).toHaveAttribute("data-selected", "true");
    await expect(
      kind === "message" ? title : steps.nth(index).locator("a"),
    ).toBeFocused();
  }
});

test("given Ctrl and the wheel then the drawing keeps the place of the pointer", async ({
  page,
}) => {
  await page.goto("/s/5g/3a/main");
  const diagram = page.locator(".diagram");
  await diagram.evaluate((element) => {
    element.scrollIntoView();
  });
  const frame = await diagram.boundingBox();
  const before = await getDrawingBox(page);
  const x = (frame?.x ?? 0) + 400;
  const y = (frame?.y ?? 0) + 250;
  await page.mouse.move(x, y);
  await page.keyboard.down("Control");
  for (let count = 0; count < 4; count += 1) {
    await page.mouse.wheel(0, -100);
  }
  await page.keyboard.up("Control");

  await expect
    .poll(async () => (await getDrawingBox(page)).width / before.width)
    .toBeCloseTo(Math.exp(0.8), 2);
  const after = await getDrawingBox(page);
  // One pixel, because a scroll box rounds its position.
  expect(
    Math.abs((x - after.x) / after.width - (x - before.x) / before.width) *
      after.width,
  ).toBeLessThan(1.5);
  expect(await page.evaluate(() => window.visualViewport?.scale)).toBe(1);

  // The mouse then moves the drawing, and the end of the drag opens nothing.
  await page.mouse.down();
  await page.mouse.move(x - 120, y - 60, { steps: 4 });
  await page.mouse.up();
  const moved = await getDrawingBox(page);
  expect(Math.round(moved.x - after.x)).toBe(-120);
  expect(Math.round(moved.y - after.y)).toBe(-60);
  await expect(page).toHaveURL(/\/main$/);
});

test("given a drag that starts on a step then the step is not chosen", async ({
  page,
}) => {
  await page.goto("/s/5g/3a/main");
  await page.locator(".diagram").focus();
  for (let count = 0; count < 4; count += 1) {
    await page.keyboard.press("+");
  }
  const label = page.locator('[data-step="s2"] text').first();
  const box = await label.boundingBox();
  const x = (box?.x ?? 0) + 5;
  const y = (box?.y ?? 0) + 5;
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x - 80, y - 20, { steps: 4 });
  await page.mouse.up();
  await expect(page).toHaveURL(/\/main$/);

  await label.click();
  await expect(page).toHaveURL(/step=s2/);
});

test("given the zoom modes then the drawing fits its box", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 600 });
  await page.goto("/s/5g/3a/main");
  const measure = () =>
    page.locator(".diagram").evaluate((box) => ({
      isWide: box.scrollWidth > box.clientWidth,
      isHigh: box.scrollHeight > box.clientHeight,
      free:
        box.clientWidth -
        (box.querySelector(".diagram-body")?.getBoundingClientRect().width ??
          0),
    }));

  await page.locator(".diagram").focus();
  await page.keyboard.press("0");
  await expect
    .poll(async () => Math.abs((await measure()).free))
    .toBeLessThan(1);
  expect((await measure()).isWide).toBe(false);

  // The mode follows the box, which is narrower beside the popup.
  await page.locator('[data-step="s2"] a').click();
  await expect(getPopup(page)).toBeVisible();
  await expect
    .poll(async () => Math.abs((await measure()).free))
    .toBeLessThan(1);

  await page.getByRole("button", { name: "Vừa cả màn hình" }).click();
  await expect
    .poll(async () => {
      const { isWide, isHigh } = await measure();
      return isWide || isHigh;
    })
    .toBe(false);
});

/** What the arrows of 4g/3a tell: the step, its state and its words. */
function readArrows(page: Page) {
  return page
    .locator(".diagram-step")
    .evaluateAll((steps) =>
      steps.map((step) => [
        step.getAttribute("data-step"),
        step.getAttribute("data-state"),
        step.querySelector("a")?.getAttribute("aria-label"),
      ]),
    );
}

function getPicker(page: Page) {
  return page.getByRole("combobox", { name: "Chọn bằng chứng" });
}

test("given another pack when it is chosen then the popup follows, and the link keeps it", async ({
  page,
  context,
}) => {
  await page.goto(`${FIRST_STEP}&tab=decoded`);
  const popup = getPopup(page);
  const frame = popup.getByText(/Frame \d+/);
  const firstFrame = await frame.textContent();
  const arrows = await readArrows(page);
  const picker = getPicker(page);
  await expect(picker.locator("option")).toHaveText([
    "4g/3a – thành công (mặc định)",
    "4g/one-ue – thành công",
  ]);

  await picker.selectOption({ index: 1 });

  await expect(frame).not.toHaveText(firstFrame ?? "");
  const secondFrame = await frame.textContent();
  await expect(page).toHaveURL(/[?&]pack=ep-[0-9a-f]+-\d+/);
  await expect(page.locator(".evidence")).toContainText("4g/one-ue");
  // The diagram has the same steps, whatever the pack.
  expect((await readArrows(page)).map(([id]) => id)).toEqual(
    arrows.map(([id]) => id),
  );
  await popup.getByRole("tab", { name: "Hex" }).click();
  await expect(popup.locator("[data-pdu]").first()).toBeVisible();

  // Another person opens the link.
  const other = await context.newPage();
  await other.goto(page.url());
  await expect(getPopup(other).getByText(/Frame \d+/)).toHaveText(
    secondFrame ?? "",
  );
  const chosen = await picker.inputValue();
  await expect(getPicker(other)).toHaveValue(chosen);
  await other.keyboard.press("Escape");
  await other.locator('[data-step="s4"] a').click();
  await expect(other).toHaveURL(new RegExp(`pack=${chosen}.*step=s4`));

  await picker.selectOption({ index: 0 });
  await expect(frame).toHaveText(firstFrame ?? "");
  await expect(page).not.toHaveURL(/pack=/);
});

test("given a pack without one packet and with a failure when it is chosen then the arrow and the notice tell it", async ({
  page,
}) => {
  // No lab trace has a failure yet, so the files of a real pack change here.
  let packId = "";
  await page.route("**/static/evidence/index.json", async (route) => {
    const response = await route.fetch();
    const index = await response.json();
    const pack = index.variants["4g/3a"].packs[1];
    packId = pack.pack_id;
    pack.outcome = "failure::s1ap.Example:15";
    await route.fulfill({ response, json: index });
  });
  await page.route("**/static/evidence/*/bindings.json", async (route) => {
    const response = await route.fetch();
    const document = await response.json();
    if (document.pack_id === packId) {
      const binding = document.bindings.find(
        ({ step }: { step: string }) => step === "4g/3a/main/s2",
      );
      Object.assign(binding, { state: "NO_PACKET", message_keys: [] });
    }
    await route.fulfill({ response, json: document });
  });
  await page.goto("/s/4g/3a/main");
  const step = page.locator('.diagram-step[data-step="s2"]');
  await expect(step).toHaveAttribute("data-state", "BOUND");
  const notice = page.locator('[data-outcome="failure"]');
  await expect(notice).toHaveCount(0);

  await getPicker(page).selectOption({ index: 1 });

  await expect(step).toHaveAttribute("data-state", "NO_PACKET");
  await expect(notice).toContainText("s1ap.Example:15");
  await step.locator("a").click();
  await expect(
    getPopup(page).getByRole("tab", { name: "Decoded" }),
  ).toBeDisabled();
  await page.goBack();
  await page.goBack();
  await expect(step).toHaveAttribute("data-state", "BOUND");
  await expect(notice).toHaveCount(0);
});

test("given the comparison of 4a then the steps that match are in one row", async ({
  page,
}) => {
  await page.goto("/c/4g/4a");
  const getTop = async (key: string) => {
    const area = page.locator(`[data-step="${key}"] .step-area`);
    return (await area.boundingBox())?.y ?? NaN;
  };
  await expect(page.locator("[data-side]")).toHaveCount(2);
  await expect(page.locator(".pair-lines line")).toHaveCount(11);

  for (const [left, right] of [
    ["s4", "s4"],
    ["s6", "s7"],
    ["s10", "s13"],
    ["s12", "s15"],
  ]) {
    const distance =
      (await getTop(`4g/4a/main/${left}`)) -
      (await getTop(`5g/4a/main/${right}`));
    expect(Math.abs(distance)).toBeLessThan(1);
  }
});

test("given the comparison when a message is open then the popup and the keys go to the other side", async ({
  page,
}) => {
  await page.goto("/c/4g/3a");
  const left = page.locator('[data-step="4g/3a/main/s2"] a');
  const right = page.locator('[data-step="5g/3a/main/s2"] a');
  await left.click();
  const popup = getPopup(page);
  await expect(popup.locator(".protocol")).toHaveText("s1ap");
  await popup.getByRole("link", { name: /5GS: 2$/ }).click();
  await expect(popup.locator(".protocol")).toHaveText("ngap");
  await expect(popup.getByRole("treeitem").nth(2)).toBeVisible();

  await page.keyboard.press("Escape");
  await expect(popup).toHaveCount(0);
  await expect(right).toBeFocused();
  await page.keyboard.press("ArrowLeft");
  await expect(left).toBeFocused();
  await expect(popup.locator(".protocol")).toHaveText("s1ap");
});

/** A step of the registration that asks the UDM several times. */
const REGISTRATION = "/s/5g/1a/registration";

for (const [step, ends] of [
  ["s3", "AMF → UDM"],
  ["s3a", "UDM → AMF"],
] as const) {
  test(`given the SBI step ${step} with several messages then each one opens`, async ({
    page,
  }) => {
    await page.goto(`${REGISTRATION}?step=${step}`);
    const popup = getPopup(page);
    const messages = popup.locator(".popup-messages button");
    await expect(messages).toHaveCount(3);
    await expect(messages.first()).toHaveText(
      new RegExp(`^1\\. \\+[\\d.]+ ms · ${ends} · Frame \\d+$`),
    );
    const frames = (await messages.allTextContents()).map(
      (text) => /Frame \d+$/.exec(text)?.[0] ?? "",
    );
    expect(new Set(frames).size).toBe(3);

    // With the mouse, in the three tabs.
    for (const [index, frame] of frames.entries()) {
      await messages.nth(index).click();
      await expect(messages.nth(index)).toHaveAttribute("aria-current", "true");
      await expect(popup.locator(".popup-facts")).toContainText(`${frame}`);
      await popup.getByRole("tab", { name: "Decoded" }).click();
      await expect(popup.getByRole("treeitem").nth(2)).toBeVisible();
      await popup.getByRole("tab", { name: "Hex" }).click();
      await expect(popup.locator("[data-pdu]").first()).toBeVisible();
      await popup.getByRole("tab", { name: "Spec" }).click();
      await expect(popup.getByRole("rowheader").first()).toBeVisible();
      await expect(popup.getByRole("alert")).toHaveCount(0);
    }
    await expect(page).toHaveURL(/msg=\d+\.\d+/);

    // With the keyboard, also from a node that goes away with its message.
    await popup.getByRole("tab", { name: "Decoded" }).click();
    await popup.getByRole("tree").focus();
    await page.keyboard.press("[");
    await expect(messages.nth(1)).toHaveAttribute("aria-current", "true");
    await expect(popup.getByRole("heading").first()).toBeFocused();
    await page.keyboard.press("[");
    await page.keyboard.press("[");
    await expect(messages.first()).toHaveAttribute("aria-current", "true");
    await expect(page).not.toHaveURL(/msg=/);
    await page.keyboard.press("Escape");
    await expect(popup).toHaveCount(0);
  });
}

for (const { name, path, outer, protocol, spec } of [
  {
    name: "Attach Request",
    path: "/s/4g/1a/security?step=s2",
    outer: /Initial UE Message/,
    protocol: "s1ap",
    spec: "/s1ap.InitialUEMessage.json",
  },
  {
    name: "Registration Request",
    path: "/s/5g/1a/security?step=s2",
    outer: /Initial UE Message/,
    protocol: "ngap",
    spec: "/ngap.InitialUEMessage.json",
  },
  {
    name: "Registration Accept",
    path: `${REGISTRATION}?step=s7`,
    outer: /Initial Context Setup Request/,
    protocol: "ngap",
    spec: "/ngap.InitialContextSetupRequest.json",
  },
]) {
  test(`given ${name} when its outer message opens then it has its own tabs`, async ({
    page,
  }) => {
    await page.goto(path);
    const popup = getPopup(page);
    const chain = popup.getByRole("navigation");
    const inner = chain.getByRole("button", { name });
    await expect(inner).toHaveAttribute("aria-current", "true");
    await expect(popup.getByRole("treeitem").first()).toBeVisible();

    const entry = page.waitForResponse((item) => item.url().endsWith(spec));
    await chain.getByRole("button", { name: outer }).click();
    expect((await entry).ok()).toBe(true);
    await expect(page).toHaveURL(/msg=\d+\.0/);
    await expect(popup.locator(".popup-facts")).toContainText(protocol);
    await popup.getByRole("tab", { name: "Spec" }).click();
    await expect(popup.getByRole("rowheader").first()).toBeVisible();

    // The link alone opens the outer message again.
    await page.reload();
    await expect(chain.getByRole("button", { name: outer })).toHaveAttribute(
      "aria-current",
      "true",
    );
    await inner.click();
    await expect(page).not.toHaveURL(/msg=/);
    await expect(popup.getByRole("alert")).toHaveCount(0);
  });
}

/** The bytes that the tab Hex, or the strip below the tree, shows as chosen. */
async function readSelectedText(popup: Locator) {
  const digits = await popup
    .locator(".hex-digits [data-selected]")
    .allTextContents();
  return digits
    .map((digit) => String.fromCharCode(Number.parseInt(digit, 16)))
    .join("");
}

/** The pack of the trace with TLS, whose responses come in two frames. */
async function openTLSMessage(page: Page) {
  await page.goto("/s/5g/1a/security");
  await getPicker(page).selectOption({ label: "5g/sbi-tls – thành công" });
  await page.locator('[data-step="s6a"] a').click();
  const popup = getPopup(page);
  await expect(popup.getByRole("treeitem").nth(2)).toBeVisible();
  return popup;
}

test("given a message in TLS and in two frames when a node is chosen then its block opens at its bytes", async ({
  page,
}) => {
  const popup = await openTLSMessage(page);
  const block = popup.getByLabel("Khối byte");
  for (const { text, bytes, name } of [
    // The status is in the first frame, and the body in the second one.
    { text: "String value: 5G_AKA", bytes: '"5G_AKA"', name: /^Decrypted/ },
    {
      text: "Value: application/json",
      bytes: "application/json",
      name: /^Decompressed/,
    },
  ]) {
    await popup.getByRole("tab", { name: "Decoded" }).click();
    await popup.getByRole("searchbox").fill(text);
    await popup.getByRole("treeitem", { name: text }).last().click();
    await expect.poll(() => readSelectedText(popup)).toBe(bytes);

    await popup.getByRole("tab", { name: "Hex" }).click();
    await expect(block.locator("option:checked")).toHaveText(name);
    await expect(popup.locator("[data-selected]").first()).toBeInViewport();
    await expect.poll(() => readSelectedText(popup)).toBe(bytes);
  }

  const names = await block.locator("option").allTextContents();
  expect(names.filter((name) => name.startsWith("Decrypted"))).toHaveLength(2);
  const second = names.find((name) => /^Frame \d+ /.test(name)) ?? "";
  await block.selectOption("0");
  await expect(popup.locator(".source-note")).toContainText(
    second.replace(/ \(.*/, ""),
  );
  await block.selectOption(second);
  await expect(popup.locator(".source-note")).toContainText(
    "phần còn lại của message",
  );
});

test("given a JSON body when it is shown as text then the bytes and the tree follow", async ({
  page,
}) => {
  const popup = await openTLSMessage(page);
  const choice = popup.getByRole("checkbox", { name: /văn bản JSON/ });
  await choice.check();
  const text = popup.getByRole("group", { name: "Body JSON" });
  await expect(text.locator(".json-line").first()).toHaveText("{");
  await expect(text).toContainText('"authType": "5G_AKA",');
  await expect(text.locator("[data-masked]").first()).toBeVisible();

  await text.getByText('"5G_AKA"').click();
  await expect.poll(() => readSelectedText(popup)).toBe('"5G_AKA"');
  await text.focus();
  await page.keyboard.press("ArrowDown");
  await expect
    .poll(() => readSelectedText(popup))
    .toBe('"authenticationVector"');

  // The next message opens in the same way.
  await page.locator('[data-step="s7"] a').click();
  await expect(choice).toBeChecked();
  await expect(text.locator(".json-line").first()).toHaveText("{");
  await choice.uncheck();
  await expect(popup.getByRole("tree")).toBeVisible();
});

for (const { path, node } of [
  { path: "/s/4g/1a/security?step=s9", node: "Security header type" },
  { path: "/s/5g/1a/security?step=s12", node: "Security header type" },
]) {
  test(`given ${path} with NAS that PSIM opened when it is compared then the change is marked`, async ({
    page,
  }) => {
    await page.goto(path);
    const popup = getPopup(page);
    await popup.getByRole("searchbox").fill(node);
    await popup.getByRole("treeitem", { name: node }).first().click();
    await popup.getByRole("tab", { name: "Hex" }).click();
    const note = popup.locator(".source-note");
    await expect(note).toContainText(/nas-\d+/);
    const changed = popup.locator(".hex-digits [data-changed]");
    await expect(changed).toHaveCount(0);

    await popup.getByRole("checkbox", { name: "So với byte gốc" }).check();
    await expect(changed).toHaveCount(1);
    await expect(popup.getByText("Khác 1 byte")).toBeVisible();
    // The changed byte is the one with the type of the security header.
    await expect(changed).toHaveAttribute("data-selected", "true");
    const opened = await changed.textContent();

    const block = popup.getByLabel("Khối byte");
    await block.selectOption(
      (await block.locator("option").last().textContent()) ?? "",
    );
    await expect(note).toContainText("trace gốc");
    await expect(changed).toHaveCount(1);
    await expect(changed).toHaveAttribute("data-selected", "true");
    expect(await changed.textContent()).not.toBe(opened);
  });
}

function getSpecRow(popup: Locator, name: string) {
  return popup.locator("tbody tr").filter({
    has: popup.page().getByRole("rowheader", { name: new RegExp(`${name}$`) }),
  });
}

test("given an IE in the tab Spec when it is clicked then its node opens, and back", async ({
  page,
}) => {
  await page.goto(`${FIRST_STEP}&tab=spec`);
  const popup = getPopup(page);
  const row = getSpecRow(popup, "Cause");
  await expect(row).toHaveAttribute("data-state", "present");
  await expect(row.getByRole("img")).toHaveText("★");

  await row.locator(".spec-value").click();

  await expect(page).toHaveURL(/tab=decoded/);
  const node = popup.getByRole("treeitem", { selected: true });
  await expect(node).toBeInViewport();
  await expect(node).toContainText("Cause");
  await expect(popup.getByRole("tree")).toBeFocused();

  // From a part of the IE, back to the row of that part.
  await popup.getByRole("treeitem", { name: /user-inactivity/ }).click();
  await popup.getByRole("button", { name: "Xem trong Spec" }).click();
  const part = popup.locator("tr[aria-current]");
  await expect(part).toContainText("user-inactivity");
  await expect(part).toBeInViewport();
  await expect(part).toBeFocused();
});

interface Node {
  spec_ie?: string;
  quality?: string;
  children?: Node[];
}

/** Change the nodes of one IE, or leave them out with `null`. */
function changeIE(
  nodes: Node[],
  id: string,
  change: (node: Node) => Node | null,
): Node[] {
  return nodes.flatMap((node) => {
    const next = node.spec_ie === id ? change(node) : node;
    return next === null
      ? []
      : [
          next.children
            ? { ...next, children: changeIE(next.children, id, change) }
            : next,
        ];
  });
}

test("given the five states of an IE when the tab Spec opens then each one shows", async ({
  page,
}) => {
  // The lab sends no wrong message, so the test changes two IEs of a real one.
  await page.route(/\/messages\/.*\.json$/, async (route) => {
    const response = await route.fetch();
    const detail = (await response.json()) as { tree: Node[] };
    const cut = changeIE(detail.tree, "MME-UE-S1AP-ID", () => null);
    const tree = changeIE(cut, "eNB-UE-S1AP-ID", (node) => ({
      ...node,
      quality: "unknown",
    }));
    await route.fulfill({ response, json: { ...detail, tree } });
  });
  await page.goto(`${FIRST_STEP}&tab=spec`);
  const popup = getPopup(page);

  await expect(getSpecRow(popup, "Cause")).toHaveAttribute(
    "data-state",
    "present",
  );
  const absent = getSpecRow(popup, "GW Context Release Indication");
  await expect(absent).toHaveAttribute("data-state", "absent");
  await expect(absent).toContainText("vắng");
  const missing = getSpecRow(popup, "MME UE S1AP ID");
  await expect(missing).toHaveAttribute("data-state", "missing");
  await expect(missing).toContainText("Vắng, dù spec ghi là bắt buộc");
  const unreadable = getSpecRow(popup, "eNB UE S1AP ID");
  await expect(unreadable).toHaveAttribute("data-state", "unreadable");
  await expect(unreadable.locator("code")).toHaveText(/^[0-9a-f]{2}( |$)/);

  // A real message of the lab has parts that its entry does not have.
  await page.goto("/s/4g/1a/session?step=s5&tab=spec");
  const others = popup.locator('tbody[data-group="others"]');
  await expect(others).toContainText("Không có trong entry");
  await expect(others.locator('[data-state="outside"]')).toHaveCount(3);
});

test("given real packs when the tab Spec opens then no IE is missing", async ({
  page,
}) => {
  const popup = getPopup(page);
  for (const { path } of VARIANTS) {
    await page.goto(path);
    const steps = page.locator('.diagram-step[data-state="BOUND"] a');
    await expect(steps.first()).toBeVisible();
    for (let index = 0; index < (await steps.count()); index += 1) {
      await steps.nth(index).click();
      await popup.getByRole("tab", { name: "Spec" }).click();
      await expect(popup.locator(".spec-value").first()).toBeVisible();
      await expect(popup.locator('[data-state="missing"]')).toHaveCount(0);
    }
  }
});

test("given the buttons to copy when they are clicked then the clipboard has the text", async ({
  page,
  context,
  browserName,
}) => {
  // Firefox has no such permission, and its project has a setting instead.
  if (browserName === "chromium") {
    await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  }
  const popup = getPopup(page);
  const copy = async (name: string) => {
    await popup.getByRole("button", { name }).click();
    await expect(popup.getByText("Đã chép.").first()).toBeVisible();
    return page.evaluate(() => navigator.clipboard.readText());
  };
  await page.goto(FIRST_STEP);
  await popup.getByRole("searchbox").fill("user-inactivity");
  await popup.getByRole("treeitem", { name: /user-inactivity/ }).click();
  expect(await copy("Chép dòng")).toContain("user-inactivity");
  expect(await copy("Chép byte")).toMatch(/^[0-9a-f]{2}$/);

  // Bytes that a drag chose, also over a node that has other bytes.
  await popup.getByRole("tab", { name: "Hex" }).click();
  const cells = popup.locator(".hex-digits [data-offset]");
  const expected = (await cells.allTextContents())
    .slice(1, 4)
    .map((text) => text.trim())
    .join(" ");
  await cells.nth(1).hover();
  await page.mouse.down();
  await cells.nth(3).hover();
  await page.mouse.up();
  expect(await copy("Chép byte")).toBe(expected);

  const link = await copy("Chép link đầy đủ");
  expect(link).toMatch(/step=s2&pack=ep-[^&]+&tab=hex&ie=[\d.]+&rev=\w+$/);
  const other = await context.newPage();
  await other.goto(link);
  await expect(getPopup(other).locator(".hex-path")).toBeVisible();
  await expect(
    getPopup(other).locator(".hex-digits [data-selected]").first(),
  ).toBeVisible();
});

test("given the facts about the frame when they open then they name the trace", async ({
  page,
}) => {
  await page.goto("/s/4g/3a/main?step=s3");
  const popup = getPopup(page);
  await popup.getByText("Thông tin frame").click();

  const facts = popup.locator(".popup-frame");
  await expect(facts).toContainText(/mf-[0-9a-f]+/);
  await expect(facts).toContainText(/Wireshark \d+\.\d+\.\d+/);
  await expect(facts).toContainText("duyệt ngày");
  await expect(facts).toContainText("từ message của bước trước");
});

/** Save the diagram with the keyboard, and give the file. */
async function exportDiagram(page: Page) {
  await page.getByText("Xuất và in").focus();
  await page.keyboard.press("Enter");
  await page.getByRole("button", { name: "Tải file" }).focus();
  const download = page.waitForEvent("download");
  await page.keyboard.press("Enter");
  const file = await download;
  return { name: file.suggestedFilename(), path: await file.path() };
}

test("given values with HTML when the diagram is exported then the SVG shows them as text", async ({
  page,
}) => {
  const label = '<img src=x onerror="alert(1)">';
  const node = "<b>eNB</b>";
  await page.route("**/static/scenario/*/4g/3a.json", async (route) => {
    const response = await route.fetch();
    const variant = await response.json();
    variant.screens[0].steps[0].label = { vi: label };
    await route.fulfill({ response, json: variant });
  });
  await page.route("**/static/evidence/*/bindings.json", async (route) => {
    const response = await route.fetch();
    const document = await response.json();
    document.roles.enb = node;
    await route.fulfill({ response, json: document });
  });
  await page.goto("/s/4g/3a/main");
  await expect(page.locator(".diagram-step").first()).toBeVisible();
  // The file is for paper, whatever the theme of the page.
  await page.emulateMedia({ colorScheme: "dark" });
  const file = await exportDiagram(page);
  expect(file.name).toBe("4g-3a-main.svg");

  // The file alone, without the application and its styles.
  const svg = await readFile(file.path, "utf8");
  expect(svg).not.toMatch(/var\(|light-dark|currentcolor|<style/i);
  const faults: string[] = [];
  page.on("dialog", (dialog) => {
    faults.push(dialog.message());
    void dialog.dismiss();
  });
  page.on("pageerror", (error) => faults.push(error.message));
  await page.route("**/exported.svg", (route) =>
    route.fulfill({ contentType: "image/svg+xml", body: svg }),
  );
  await page.goto("/exported.svg");
  const texts = await page.locator("text").allTextContents();
  expect(texts.join("").replaceAll(" ", "")).toContain("onerror=");
  expect(texts).toContain(node);
  await expect(page.locator("img, b, a, script")).toHaveCount(0);
  const ground = page.locator("svg > rect").first();
  await expect(ground).toHaveCSS("fill", "rgb(255, 255, 255)");
  await expect(page.getByText(node, { exact: true }).last()).toBeVisible();
  expect(faults).toEqual([]);
});

test("given the format PNG then the file has the chosen size", async ({
  page,
}) => {
  await page.goto("/s/5g/3a/main");
  const width = Number(
    await page.locator(".diagram-body").getAttribute("width"),
  );
  await page.getByText("Xuất và in").click();
  await page.getByLabel("Định dạng").selectOption("2");
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Tải file" }).click();
  const image = await readFile(await (await download).path());

  expect(image.toString("latin1", 1, 4)).toBe("PNG");
  // The width in the first chunk of a PNG file.
  expect(image.readUInt32BE(16)).toBe(Math.round(width * 2));
});

test("given a popup and a folded phase when the page is printed then the paper has the whole diagram and the list", async ({
  page,
}) => {
  await page.goto("/s/5g/3a/main?step=s4");
  await expect(getPopup(page)).toBeVisible();
  const count = await page.locator(".diagram-step").count();
  await page.getByRole("button", { name: "Gập hết phase" }).click();

  await page.emulateMedia({ media: "print" });
  await page.evaluate(() => window.dispatchEvent(new Event("beforeprint")));

  const copy = page.locator(".print-copy");
  await expect(copy).toBeVisible();
  await expect(page.locator(".diagram-toolbar")).toBeHidden();
  await expect(getPopup(page)).toBeHidden();
  await expect(copy.locator(".diagram-step")).toHaveCount(count);
  await expect(copy.locator(".steps .step")).toHaveCount(count);
  // The browser repeats this part on each page, and keeps a phase whole.
  await expect(copy.locator("thead")).toHaveCSS(
    "display",
    "table-header-group",
  );
  await expect(copy.locator("tbody").first()).toHaveCSS(
    "break-inside",
    "avoid",
  );
  const sizes = await page.evaluate(() => ({
    padding: getComputedStyle(document.body).paddingRight,
    free: document.documentElement.clientWidth - document.body.scrollWidth,
  }));
  expect(sizes.padding).toBe("0px");
  expect(sizes.free).toBeGreaterThanOrEqual(0);

  await page.evaluate(() => window.dispatchEvent(new Event("afterprint")));
  await page.emulateMedia({ media: null });
  await expect(copy).toHaveCount(0);
  await expect(getPopup(page)).toBeVisible();
});

/** 1280 pixels at 200 and at 400 percent. */
for (const width of [640, 320]) {
  test(`given a window of ${String(width)} pixels then only the diagram scrolls sideways`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 450 });
    await page.goto("/s/5g/3a/main");
    await expect(page.locator(".diagram-step").first()).toBeVisible();
    await page.getByText("Xuất và in").click();
    const getExcess = () =>
      page.evaluate(
        () =>
          document.documentElement.scrollWidth -
          document.documentElement.clientWidth,
      );

    expect(await getExcess()).toBeLessThanOrEqual(0);
    await page.getByRole("button", { name: "Danh sách" }).click();
    await expect(page.locator(".steps .step").first()).toBeVisible();
    expect(await getExcess()).toBeLessThanOrEqual(0);
  });
}

test("given a screen of 60 steps then it is there within 500 ms after its data", async ({
  page,
}) => {
  // No variant has so many steps, so the steps of 4g/3a come several times.
  const count = 60;
  const makeId = (index: number) => `s${String(index + 1)}`;
  await page.route("**/static/scenario/*/4g/3a.json", async (route) => {
    const response = await route.fetch();
    const variant = await response.json();
    const [screen] = variant.screens;
    const { steps } = screen;
    const [phase] = screen.phases;
    screen.steps = Array.from({ length: count }, (_, index) => ({
      ...steps[index % steps.length],
      id: makeId(index),
    }));
    screen.phases = Array.from({ length: count / 10 }, (_, index) => ({
      ...phase,
      key: `phase${String(index)}`,
      from: makeId(index * 10),
      to: makeId(index * 10 + 9),
    }));
    await route.fulfill({ response, json: variant });
  });
  await page.route("**/static/evidence/*/bindings.json", async (route) => {
    const response = await route.fetch();
    const document = await response.json();
    const [binding] = document.bindings;
    document.bindings = Array.from({ length: count }, (_, index) => ({
      ...binding,
      step: `4g/3a/main/${makeId(index)}`,
    }));
    await route.fulfill({ response, json: document });
  });
  // The browser takes both times, so the test program adds nothing.
  await page.addInitScript((wanted) => {
    const watcher = new MutationObserver(() => {
      if (document.querySelectorAll(".diagram-step").length === wanted) {
        watcher.disconnect();
        // The second frame starts after the first one is on the window.
        requestAnimationFrame(() =>
          requestAnimationFrame((now) => {
            document.documentElement.dataset.drawn = String(now);
          }),
        );
      }
    });
    watcher.observe(document, { childList: true, subtree: true });
  }, count);

  const times: number[] = [];
  for (let run = 0; run < 5; run += 1) {
    await page.goto("/s/4g/3a/main");
    const root = page.locator("html");
    await expect(root).toHaveAttribute("data-drawn", /\d/);
    times.push(
      await root.evaluate((element) => {
        const ends = performance
          .getEntriesByType("resource")
          .filter(({ name }) => /\/(3a|bindings)\.json$/.test(name))
          .map((entry) => (entry as PerformanceResourceTiming).responseEnd);
        return ends.length === 2
          ? Number(element.dataset.drawn) - Math.max(...ends)
          : NaN;
      }),
    );
  }
  console.log(
    `60 steps: ${times.map((time) => time.toFixed(0)).join(", ")} ms`,
  );
  for (const time of times) {
    expect(time).toBeGreaterThan(0);
    expect(time).toBeLessThan(500);
  }
});

test("given a case on the map when the generation changes then the case and the places stay", async ({
  page,
}) => {
  await page.goto("/h/4g");
  const map = page.getByRole("group", { name: "Bản đồ 4G" });
  await expect(map.getByRole("link")).toHaveCount(11);
  await map.getByRole("link", { name: /^Case 6:/ }).click();
  await expect(page).toHaveURL(/\/h\/4g\?case=6$/);
  const status = page.getByRole("status");
  await expect(status).toContainText("eNB-1");
  const readPlaces = () =>
    page
      .locator(".map-area, .map-hotspot circle, .map-ue")
      .evaluateAll((items) =>
        items.map((item) => {
          const { x, y } = item.getBoundingClientRect();
          return [Math.round(x), Math.round(y)];
        }),
      );
  const places = await readPlaces();

  await page.getByRole("link", { name: "5GS", exact: true }).click();

  await expect(page).toHaveURL(/\/h\/5g\?case=6$/);
  await expect(page.locator('.map-hotspot[data-case="6"]')).toHaveAttribute(
    "data-selected",
    "true",
  );
  await expect(status).toContainText("gNB-1");
  await expect(getCase(page)).toContainText("5g/6a");
  expect(await readPlaces()).toEqual(places);

  await page.goBack();
  await expect(page).toHaveURL(/\/h\/4g\?case=6$/);
});

test("given a narrow window when a case is chosen then its UE is visible", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 800 });
  await page.goto("/h/5g?case=10");
  await expect(page.locator(".map-ue")).toBeInViewport({ ratio: 0.9 });
  const { width, isScrolled } = await page
    .locator(".story-map-box")
    .evaluate((box) => ({
      width: document.documentElement.scrollWidth,
      isScrolled: box.scrollLeft > 0,
    }));
  // The box scrolls, and the page does not.
  expect(width).toBe(390);
  expect(isScrolled).toBe(true);
});

// Case 11 of 5GS shows 5g/1b again, so it counts only once.
for (const [generation, total] of [
  ["4g", 11],
  ["5g", 12],
] as const) {
  test(`given Home of ${generation} when each case opens then the ${String(total)} variants of the story open`, async ({
    page,
  }) => {
    const opened = new Set<string>();
    await page.goto(`/h/${generation}`);
    const map = page.getByRole("group", { name: /^Bản đồ/ });
    for (let number = 1; number <= 11; number += 1) {
      await map
        .getByRole("link", { name: new RegExp(`^Case ${String(number)}:`) })
        .click();
      const rows = getCase(page).getByRole("link");
      await expect(rows.first()).toBeFocused();
      const count = await rows.count();
      for (let index = 0; index < count; index += 1) {
        const name = await rows.nth(index).locator(".variant-key").innerText();
        await rows.nth(index).click();
        await expect(page).toHaveURL(new RegExp(`/s/${name}/[a-z]+$`));
        await expect(page.locator(".diagram-step").first()).toBeVisible();
        opened.add(name);
        // The case is in the address, so it is still open.
        await page.goBack();
        await expect(rows.nth(index)).toBeVisible();
      }
    }
    expect(opened.size).toBe(total);
  });
}

/** What the page tells at each stage: once from the panel, once below the map. */
async function followStory(page: Page) {
  const next = page.getByRole("button", { name: "Tới" });
  const told: string[] = [];
  while ((await next.getAttribute("aria-disabled")) !== "true") {
    await next.click();
    const count = told.length + 1;
    await expect(
      page.getByText(`Đã kể ${String(count)} trên 18`),
    ).toBeVisible();
    await expect(page.locator(".story-map")).not.toHaveAttribute("data-motion");
    const [heading, status, symbol] = await Promise.all([
      getCase(page).getByRole("heading", { level: 2 }).innerText(),
      page.getByRole("status").innerText(),
      page.locator(".map-ue text").textContent(),
    ]);
    told.push([heading, status, symbol].join(" | ").replace(/\s+/g, " "));
  }
  return told;
}

for (const generation of ["4g", "5g"]) {
  test(`given ${generation} and less motion when the story goes on then it tells the eleven cases`, async ({
    page,
  }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto(`/h/${generation}`);
    const told = await followStory(page);

    expect(told).toHaveLength(18);
    const cases = told.map((text) => Number(/Case (\d+)/.exec(text)?.[1]));
    expect(cases).toEqual([
      1, 2, 1, 3, 4, 3, 5, 4, 6, 3, 7, 4, 8, 3, 9, 4, 10, 11,
    ]);
    // The picture and the words tell the same state.
    for (const text of told) {
      const state = /UE · (\w+)$/.exec(text)?.[1] ?? "?";
      expect(text).toMatch(new RegExp(`Sau case .* ${state} .*UE ·`));
    }
    // Nothing moves on the page.
    expect(await page.evaluate(() => document.getAnimations().length)).toBe(0);
  });
}

test("given motion when case 6 plays then the UE goes along its way, and its lines change", async ({
  page,
}) => {
  await page.goto("/h/4g?case=6");
  const map = page.locator(".story-map");
  const ue = page.locator(".map-ue");
  const readLeft = async () => (await ue.boundingBox())?.x ?? NaN;
  const start = await readLeft();
  await page.evaluate(() => {
    const places: number[] = [];
    const element = document.querySelector(".map-ue");
    const watch = () => {
      if (element) places.push(element.getBoundingClientRect().x);
      document.documentElement.dataset.places = places.join();
      requestAnimationFrame(watch);
    };
    watch();
  });

  await page.getByRole("button", { name: "Tới" }).click();

  await expect(map).toHaveAttribute("data-motion", "way");
  await expect(map).not.toHaveAttribute("data-motion");
  const end = await readLeft();
  expect(end).toBeGreaterThan(start + 50);
  const places = await page.evaluate(() =>
    (document.documentElement.dataset.places ?? "").split(",").map(Number),
  );
  const between = places.filter((x) => x > start + 5 && x < end - 5);
  expect(between.length).toBeGreaterThan(3);
  await expect(page.getByRole("status")).toContainText("eNB-2");

  // Back in the history, nothing plays again.
  await page.reload();
  await expect(page.getByRole("status")).toContainText("Sau case 6");
  await expect(map).not.toHaveAttribute("data-motion");
});

test("given only the keyboard when a case is open then the arrows, Enter and Escape work", async ({
  page,
}) => {
  await page.goto("/h/5g");
  const hotspot = page.locator('.map-hotspot[data-case="11"] a');
  await hotspot.focus();
  await page.keyboard.press("Enter");
  const rows = getCase(page).getByRole("link");
  await expect(rows.first()).toBeFocused();
  await page.keyboard.press("ArrowDown");
  await expect(rows.nth(1)).toBeFocused();

  await page.keyboard.press("Escape");
  await expect(getCase(page)).toHaveCount(0);
  await expect(hotspot).toBeFocused();

  await page.keyboard.press("Enter");
  await expect(rows.first()).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/s\/5g\/11a\//);
});

for (const width of [390, 320]) {
  test(`given a window of ${String(width)} pixels when the story goes on then the panel leaves the UE visible`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 800 });
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto("/h/4g");
    const next = page.getByRole("button", { name: "Tới" });
    for (let stage = 1; stage <= 18; stage += 1) {
      await next.click();
      await expect(getCase(page)).toBeVisible();
      await expect
        .poll(async () => {
          const [ue, panel] = await Promise.all([
            page.locator(".map-ue").boundingBox(),
            getCase(page).boundingBox(),
          ]);
          return (
            ue !== null &&
            panel !== null &&
            ue.y >= 0 &&
            ue.y + ue.height <= panel.y &&
            ue.x >= 0 &&
            ue.x + ue.width <= width
          );
        })
        .toBe(true);
    }
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBe(width);
  });
}
