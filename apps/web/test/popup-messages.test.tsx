import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it } from "vitest";

import { ROUTES } from "../src/app/routes";
import type { MessageDetail } from "../src/schema/message-detail-1.gen";
import { usePreferences } from "../src/ui/preferences";
import { makeBindings, makeEvidenceIndex, makePack } from "./evidence";
import { makeDetail } from "./message-detail";
import { serveStaticRoot } from "./static-root";

const PACK = "ep-3f9a0c11d2e7-1";
const FIRST_TIME = 1_796_117_400_000_000_000;

/** Frame 1532 has three messages, one inside the other. */
const MESSAGES: MessageDetail[] = [
  makeMessage("1532.0", "Uplink Transport", 0),
  makeMessage("1532.1", "Mobility Message", 0, "1532.0"),
  makeMessage("1532.2", "Session Message", 0, "1532.1"),
  makeMessage("1534.0", "Session Message", 2),
  makeMessage("1536.0", "Session Message", 4.5),
];

function makeMessage(
  key: string,
  name: string,
  milliseconds: number,
  parent: string | null = null,
): MessageDetail {
  const detail = makeDetail(key, { parent });
  return {
    ...detail,
    frame: { ...detail.frame, ts: FIRST_TIME + milliseconds * 1e6 },
    summary: {
      protocol: "s1ap",
      msg_type: `s1ap.${name.replace(" ", "")}`,
      msg_name: name,
      interface: "S1-MME",
      src_node: "eNB-A",
      dst_node: parent === null ? "MME-1" : "ue",
    },
  };
}

function openPage(search: string, keys = ["1532.2", "1534.0", "1536.0"]) {
  const document = makeBindings(PACK);
  const [first, ...others] = document.bindings;
  if (!first) {
    throw new Error("the pack has no binding");
  }
  serveStaticRoot({
    "evidence/index.json": makeEvidenceIndex(PACK, [makePack(PACK)]),
    [`evidence/${PACK}/bindings.json`]: {
      ...document,
      bindings: [
        { ...first, state: "BOUND_MULTI", message_keys: keys },
        ...others,
      ],
    },
    ...Object.fromEntries(
      MESSAGES.map((item) => [
        `evidence/${PACK}/messages/${item.key}.json`,
        item,
      ]),
    ),
  });
  const router = createMemoryRouter(ROUTES, {
    initialEntries: [`/s/4g/3a/main${search}`],
  });
  render(<RouterProvider router={router} />);
  return router;
}

async function findList() {
  const heading = await screen.findByRole("heading", { name: /message \(/ });
  const list = heading.nextElementSibling;
  if (!(list instanceof HTMLElement)) {
    throw new Error("the popup has no list of messages");
  }
  return within(list);
}

beforeEach(() => {
  usePreferences.setState(usePreferences.getInitialState(), true);
});

describe("Step with several messages", () => {
  it("given three messages, then the list has their times and nodes", async () => {
    openPage("?step=s2");
    const list = await findList();

    await waitFor(() => {
      expect(
        list.getAllByRole("button").map((item) => item.textContent),
      ).toEqual([
        "1. +0.0 ms · eNB-A → ue · Frame 1532",
        "2. +2.0 ms · eNB-A → MME-1 · Frame 1534",
        "3. +4.5 ms · eNB-A → MME-1 · Frame 1536",
      ]);
    });
    expect(list.getByRole("button", { current: true })).toHaveTextContent(
      /^1\./,
    );
  });

  it("given another message, when it is chosen, then the link names it", async () => {
    const router = openPage("?step=s2&ie=0.0");
    const list = await findList();

    await userEvent.click(await list.findByRole("button", { name: /1534/ }));
    expect(router.state.location.search).toBe("?step=s2&msg=1534.0");
    expect(await screen.findByText("Có nhiều gói. Frame 1534")).toBeVisible();

    await userEvent.click(list.getByRole("button", { name: /1532/ }));
    expect(router.state.location.search).toBe("?step=s2");
  });

  it("given the brackets, then they stop at both ends", async () => {
    const router = openPage("?step=s2");
    await findList();
    const getKey = () =>
      new URLSearchParams(router.state.location.search).get("msg");

    await userEvent.keyboard("[[[[");
    expect(getKey()).toBeNull();
    await userEvent.keyboard("]");
    await waitFor(() => {
      expect(getKey()).toBe("1534.0");
    });
    await userEvent.keyboard("]]]");
    await waitFor(() => {
      expect(getKey()).toBe("1536.0");
    });
    // Two fast presses. The first bracket of each pair is an escape.
    await userEvent.keyboard("[[[[");
    await waitFor(() => {
      expect(getKey()).toBeNull();
    });
  });

  it("given a search field, then a bracket is only text", async () => {
    const router = openPage("?step=s2");
    const field = await screen.findByRole("searchbox", { name: /nhãn/ });
    await userEvent.type(field, "]");

    expect(field).toHaveValue("]");
    expect(router.state.location.search).toBe("?step=s2");
  });

  it("given another step, when it is chosen, then the message goes", async () => {
    const router = openPage("?step=s2&msg=1534.0&tab=hex");
    await findList();

    await userEvent.click(screen.getByRole("link", { name: /^6/ }));
    expect(router.state.location.search).toBe("?step=s6&tab=hex");
  });

  it("given one message, then there is no list", async () => {
    openPage("?step=s2", ["1534.0"]);
    await screen.findByRole("tree");

    expect(screen.queryByRole("heading", { name: /message \(/ })).toBeNull();
    expect(screen.queryByRole("navigation", { name: /lồng/ })).toBeNull();
  });
});

describe("Message inside another one", () => {
  it("given two outer messages, then each one opens, and back", async () => {
    const router = openPage("?step=s2", ["1532.2"]);
    const chain = within(
      await screen.findByRole("navigation", { name: "Message lồng nhau" }),
    );
    expect(
      chain.getAllByRole("button").map((item) => item.textContent),
    ).toEqual([
      "Session Message s1ap",
      "Mobility Message s1ap",
      "Uplink Transport s1ap",
    ]);

    const outer = chain.getByRole("button", { name: /Uplink/ });
    await userEvent.click(outer);
    expect(router.state.location.search).toBe("?step=s2&msg=1532.0");
    expect(outer).toHaveFocus();
    expect(outer).toHaveAttribute("aria-current", "true");
    await screen.findByRole("tree");
    expect(screen.getByRole("dialog")).toHaveTextContent("eNB-A → MME-1");
    // The words of the author are about the message of the step.
    expect(screen.queryByRole("img", { name: /IE cần chú ý/ })).toBeNull();

    await userEvent.click(chain.getByRole("button", { name: /Session/ }));
    expect(router.state.location.search).toBe("?step=s2");
  });

  it("given an outer message, then the brackets go on from the inner one", async () => {
    const router = openPage("?step=s2&msg=1532.1");
    await screen.findByRole("button", { name: /Mobility/, current: true });

    await userEvent.keyboard("]");
    expect(router.state.location.search).toBe("?step=s2&msg=1534.0");
  });

  it("given an outer message without an entry, then the tab Spec is off", async () => {
    openPage("?step=s2&msg=1532.0&tab=spec");

    await waitFor(() => {
      expect(screen.getByRole("tab", { name: "Spec" })).toBeDisabled();
    });
    expect(await screen.findByRole("tree")).toBeVisible();
  });

  it("given a message of another step, then the main one opens", async () => {
    openPage("?step=s2&msg=99.0");

    const list = await findList();
    expect(list.getByRole("button", { current: true })).toHaveTextContent(
      /^1\./,
    );
    expect(await screen.findByRole("tree")).toBeVisible();
  });
});
