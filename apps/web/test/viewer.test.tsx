import { focusManager } from "@tanstack/react-query";
import { act, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ROUTES } from "../src/app/routes";
import type {
  BuiltVariant,
  ScenarioIndex,
} from "../src/schema/built-content-1.gen";
import { usePreferences } from "../src/ui/preferences";
import { makeBindings, makeEvidenceIndex, makePack } from "./evidence";
import { readBuiltFile, readContentRev, serveStaticRoot } from "./static-root";

const PACK = "ep-3f9a0c11d2e7-1";

function openPage(path: string) {
  const router = createMemoryRouter(ROUTES, { initialEntries: [path] });
  render(<RouterProvider router={router} />);
  return router;
}

function findSteps() {
  return within(screen.getByRole("main")).findAllByRole("link", {
    name: /^\d/,
  });
}

beforeEach(() => {
  usePreferences.setState(usePreferences.getInitialState(), true);
});

describe("Viewer on the static files of 4g/3a", () => {
  it("given the first page, when a variant is chosen, then it opens", async () => {
    serveStaticRoot();
    const router = openPage("/");

    await userEvent.click(
      await screen.findByRole("link", { name: "Case 3 S1 Release" }),
    );
    await userEvent.click(screen.getByRole("link", { name: /4g\/3a/ }));

    expect(
      await screen.findByRole("heading", {
        level: 1,
        name: "S1 Release do eNB khởi tạo",
      }),
    ).toBeVisible();
    expect(router.state.location.pathname).toBe("/s/4g/3a/main");
    const facts = screen.getByRole("heading", { level: 1 }).parentElement;
    expect(facts).toHaveTextContent(/Connected.*Idle/);
    expect(screen.getByText(/chưa có trace/)).toBeVisible();
  });

  it("given the skip link, when it is used, then the route stays", async () => {
    serveStaticRoot();
    const router = openPage("/h/4g");
    await screen.findByRole("navigation", { name: "Chọn một case" });

    await userEvent.click(screen.getByText("Tới nội dung chính"));

    expect(screen.getByRole("main")).toHaveFocus();
    expect(router.state.location.hash).toBe("");
  });

  it("given the screen, when it opens, then the nine steps are in order", async () => {
    serveStaticRoot();
    openPage("/s/4g/3a/main");

    const steps = await findSteps();

    expect(steps).toHaveLength(9);
    expect(steps[1]).toHaveAccessibleName(
      /^2, UE Context Release Request, S1-MME, eNB → MME/,
    );
    expect(steps[4]).toHaveAccessibleName(/5.*eNB ↔ S-GW/);
  });

  it("given the screen, when a step is chosen, then the address has it", async () => {
    serveStaticRoot();
    const router = openPage("/s/4g/3a/main");

    await userEvent.click(await screen.findByRole("link", { name: /^2/ }));

    expect(router.state.location.search).toBe("?step=s2");
    expect(screen.getByRole("link", { name: /^2/ })).toHaveAttribute(
      "aria-current",
      "step",
    );
    expect(
      await screen.findByText("radioNetwork: user-inactivity"),
    ).toBeVisible();

    await act(() => router.navigate(-1));
    expect(router.state.location.search).toBe("");
    expect(screen.queryByText("radioNetwork: user-inactivity")).toBeNull();
  });

  it("given a removed step, when the link opens, then a notice tells it", async () => {
    serveStaticRoot();
    openPage("/s/4g/3a/main?step=s99");

    expect(await screen.findByText(/Bước trong link không còn/)).toBeVisible();
    expect(await findSteps()).toHaveLength(9);
  });

  it.each(["/s/4g/9d/main", "/s/4g/3a/other", "/s/6g/3a/main", "/none"])(
    "given the wrong path %s, when it opens, then there is a way home",
    async (path) => {
      serveStaticRoot();
      openPage(path);

      const problem = await screen.findByRole("alert");

      expect(problem).toHaveTextContent("Không tìm thấy trang này");
      expect(within(problem).getByRole("link")).toBeVisible();
    },
  );

  it("given a pack, when the screen opens, then steps show their state", async () => {
    serveStaticRoot({
      "evidence/index.json": makeEvidenceIndex(PACK, [
        makePack(PACK, { label: "Lab 1" }),
      ]),
      [`evidence/${PACK}/bindings.json`]: makeBindings(PACK),
    });
    openPage("/s/4g/3a/main");

    expect(
      await screen.findByRole("link", { name: /^2.*Có gói$/ }),
    ).toBeVisible();
    expect(
      screen.getByRole("link", { name: /^6.*Có gói, không đọc được$/ }),
    ).toBeVisible();
    expect(screen.getByText("Bằng chứng: Lab 1")).toBeVisible();
    expect(screen.getByText("Có gói: 1")).toBeVisible();
    expect(screen.getByText("eNB-A")).toBeVisible();
  });

  it("given text with HTML, when it is shown, then it stays text", async () => {
    const rev = await readContentRev();
    const variant = await readBuiltFile(`scenario/${rev}/4g/3a.json`);
    const title = "<img src=x onerror=alert(1)>";
    serveStaticRoot({
      [`scenario/${rev}/4g/3a.json`]: {
        ...(variant as object),
        title: { vi: title },
      },
    });
    openPage("/s/4g/3a/main");

    expect(
      await screen.findByRole("heading", { level: 1, name: title }),
    ).toBeVisible();
    expect(document.querySelector("img")).toBeNull();
  });
});

describe("Diagram", () => {
  it("given a lifeline is hidden, then its steps still leave a trace", async () => {
    serveStaticRoot();
    openPage("/s/4g/3a/main");

    await userEvent.click(await screen.findByRole("checkbox", { name: "eNB" }));

    expect(screen.getByText(/MME đang ẩn|1 bước đang ẩn/)).toBeVisible();
    expect(
      screen.getByRole("link", { name: /^2, UE Context Release Request/ }),
    ).toBeVisible();

    await userEvent.click(screen.getByRole("button", { name: "Hiện tất cả" }));
    expect(screen.queryByText(/bước đang ẩn/)).toBeNull();
  });

  it("given a chosen step, when the list opens, then it is still chosen", async () => {
    serveStaticRoot();
    openPage("/s/4g/3a/main?step=s2");

    await userEvent.click(
      await screen.findByRole("button", { name: "Danh sách" }),
    );

    expect(screen.queryByRole("group", { name: "Lifeline" })).toBeNull();
    expect(screen.getByRole("link", { name: /^2/ })).toHaveAttribute(
      "aria-current",
      "step",
    );
    expect(await findSteps()).toHaveLength(9);
  });

  it("given a collapsed lifeline, when the screen opens, then it is hidden", async () => {
    const rev = await readContentRev();
    const path = `scenario/${rev}/4g/3a.json`;
    const variant = (await readBuiltFile(path)) as BuiltVariant;
    for (const item of variant.screens[0]?.lifelines ?? []) {
      item.collapsed = item.key === "pgw";
    }
    serveStaticRoot({ [path]: variant });
    openPage("/s/4g/3a/main");

    expect(
      await screen.findByRole("checkbox", { name: "P-GW" }),
    ).not.toBeChecked();
    expect(document.querySelector("[data-lifeline=pgw]")).toBeNull();
    expect(document.querySelector("[data-lifeline=mme]")).not.toBeNull();
  });
});

describe("Header", () => {
  it("given English, when content has only Vietnamese, then that is shown", async () => {
    serveStaticRoot();
    openPage("/s/4g/3a/main");

    await userEvent.selectOptions(
      await screen.findByLabelText("Ngôn ngữ"),
      "English",
    );

    expect(await screen.findByText(/has no trace yet/)).toBeVisible();
    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(
      "S1 Release do eNB khởi tạo",
    );
    expect(document.documentElement.lang).toBe("en");
  });

  it("given the dark theme, when chosen, then the page has it", async () => {
    serveStaticRoot();
    openPage("/h/4g");

    await userEvent.selectOptions(screen.getByLabelText("Giao diện"), "Tối");

    expect(document.documentElement.dataset.theme).toBe("dark");
  });

  it("given 5GS was open last, when the first page opens, then it is 5GS", async () => {
    serveStaticRoot();
    openPage("/h/5g");
    await screen.findByRole("navigation", { name: "Chọn một case" });

    expect(usePreferences.getState().generation).toBe("5g");
    const router = openPage("/");
    await vi.waitFor(() => {
      expect(router.state.location.pathname).toBe("/h/5g");
    });
  });
});

describe("Publication", () => {
  it("given no connection, when the page opens, then it says so", async () => {
    serveStaticRoot({ "current.json": "offline" });
    openPage("/h/4g");

    const problem = await screen.findByRole("alert", {}, { timeout: 5000 });
    expect(problem).toHaveTextContent("Không kết nối được tới máy chủ");
  });

  it("given an absent file, when the page opens, then its path is shown", async () => {
    const path = `scenario/${await readContentRev()}/4g/3a.json`;
    serveStaticRoot({ [path]: 404 });
    openPage("/s/4g/3a/main");

    expect(await screen.findByRole("alert")).toHaveTextContent(path);
  });

  it("given a newer minimum version, when the page opens, then reload", async () => {
    const current = await readBuiltFile("current.json");
    serveStaticRoot({
      "current.json": { ...(current as object), min_app_version: "99.0.0" },
    });
    openPage("/h/4g");

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Đã có bản ứng dụng mới",
    );
    expect(screen.getByRole("button", { name: "Tải lại trang" })).toBeVisible();
  });

  it("given a new publication, when the tab is active again, then it is shown", async () => {
    const rev = await readContentRev();
    const index = (await readBuiltFile(
      `scenario/${rev}/index.json`,
    )) as ScenarioIndex;
    const current = await readBuiltFile("current.json");
    const changes: Record<string, object> = {};
    serveStaticRoot(changes);
    openPage("/h/4g?case=3");
    await screen.findByRole("link", { name: /4g\/3a/ });

    changes["current.json"] = { ...(current as object), content_rev: "new1" };
    changes["scenario/new1/index.json"] = {
      ...index,
      content_rev: "new1",
      variants: [],
    };
    act(() => {
      focusManager.setFocused(false);
      focusManager.setFocused(true);
    });

    expect(
      await screen.findByText("Chưa có biến thể cho thế hệ này."),
    ).toBeVisible();
    focusManager.setFocused(undefined);
  });
});
