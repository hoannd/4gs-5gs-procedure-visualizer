import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createBrowserRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ROUTES } from "../src/app/routes";
import { openAddress } from "../src/data/open-address";
import { makeConfig, serveWithLogin } from "./oidc-server";
import { serveStaticRoot } from "./static-root";
import {
  makeJob,
  makeManifestLine,
  makeMap,
  PROBE,
  TRACE,
  TRACE_ID,
} from "./studio-answers";

vi.mock("../src/data/open-address");

const TRACE_PATH = `/studio/traces/${encodeURIComponent(TRACE_ID)}`;
const API_TRACE = `/api/v1/traces/${encodeURIComponent(TRACE_ID)}`;

type Answers = Record<string, unknown>;

/** Answer the API from a table. A `Response` is for a status. */
function answerFrom(answers: Answers) {
  const sent: { path: string; body: unknown }[] = [];
  const api = async (request: Request): Promise<Response> => {
    const path = `${request.method} ${new URL(request.url).pathname}`;
    const text = await request.text();
    sent.push({ path, body: text === "" ? null : JSON.parse(text) });
    const answer = answers[path];
    if (answer instanceof Response) return answer.clone();
    return answer === undefined
      ? Response.json({ code: "x", detail: path }, { status: 404 })
      : Response.json(answer);
  };
  const findBody = (path: string) =>
    sent.findLast((item) => item.path === path)?.body;
  return { api, findBody };
}

function loadPage(path: string) {
  cleanup();
  window.history.replaceState(null, "", path);
  const router = createBrowserRouter(ROUTES);
  render(<RouterProvider router={router} />);
  return router;
}

/** Open a page as a person with a login. */
async function openStudio(
  path: string,
  answers: Answers,
  roles = ["trace_custodian"],
) {
  const { api, findBody } = answerFrom(answers);
  // There is no publication, as on a new server.
  const server = serveWithLogin({ config: makeConfig("required"), roles, api });
  loadPage(path);
  await vi.waitFor(() => {
    expect(openAddress).toHaveBeenCalled();
  });
  const departure = vi.mocked(openAddress).mock.lastCall?.[0];
  server.login.nonce = departure?.searchParams.get("nonce") ?? "";
  const state = departure?.searchParams.get("state") ?? "";
  const router = loadPage(`/login/callback?code=c1&state=${state}`);
  return { router, findBody, server };
}

const TRACE_ANSWERS: Answers = {
  [`GET ${API_TRACE}`]: TRACE,
  [`GET ${API_TRACE}/probe`]: PROBE,
  [`GET ${API_TRACE}/topology`]: { saved: null },
  [`GET ${API_TRACE}/manifests`]: { items: [], next_cursor: null },
};

beforeEach(() => {
  vi.mocked(openAddress).mockReset();
  sessionStorage.clear();
});

describe("Way to Studio", () => {
  it.each([
    [["trace_custodian"], 1],
    [["viewer"], 0],
  ])(
    "given the roles %j, when a page opens, then %i link to Studio",
    async (roles, count) => {
      const { server } = await openStudio("/h/4g", {}, roles);
      await screen.findByRole("link", { name: /4g\/3a/ });
      await vi.waitFor(() => {
        expect(server.listSent()).toContain("GET /api/v1/me");
      });

      await vi.waitFor(() => {
        expect(screen.queryAllByRole("link", { name: "Studio" })).toHaveLength(
          count,
        );
      });
    },
  );

  it("given the static mode, when Studio opens, then it tells why it is not there", async () => {
    serveStaticRoot();
    loadPage("/studio/traces");

    expect(await screen.findByText(/không nối với API/)).toBeVisible();
  });

  it("given a server without a publication, when Studio opens, then it still works", async () => {
    const { server } = await openStudio("/studio/traces", {
      "GET /api/v1/traces": { items: [TRACE], next_cursor: null },
    });

    expect(await screen.findByRole("link", { name: "mme" })).toHaveAttribute(
      "href",
      TRACE_PATH,
    );
    expect(server.listFiles()).not.toContain("/static/current.json");
  });

  it("given a person without the role, when Studio opens, then it tells so", async () => {
    await openStudio(
      "/studio/traces",
      { "GET /api/v1/traces": Response.json({}, { status: 403 }) },
      ["viewer"],
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Vai của bạn không cho phép",
    );
  });
});

describe("Upload form", () => {
  it("given a file, when a choice is absent, then no upload starts", async () => {
    const { server } = await openStudio("/studio/traces", {
      "GET /api/v1/traces": { items: [], next_cursor: null },
    });
    const picker = await screen.findByLabelText(/Chọn file/);

    await userEvent.upload(picker, new File(["x"], "a.pcapng"));
    await userEvent.click(screen.getByRole("button", { name: "Tải lên" }));

    expect(screen.getByRole("radio", { name: "Trace thật" })).toBeDisabled();
    expect(server.listSent()).not.toContain("POST /api/v1/uploads");
  });

  it("given two files with one name, when they are chosen, then the form tells so", async () => {
    await openStudio("/studio/traces", {
      "GET /api/v1/traces": { items: [], next_cursor: null },
    });
    const picker = await screen.findByLabelText(/Chọn file/);

    await userEvent.upload(picker, new File(["x"], "a.pcapng"));
    await userEvent.upload(picker, new File(["y"], "a.pcapng"));

    expect(screen.getByRole("alert")).toHaveTextContent("cùng tên");
    expect(screen.getByRole("button", { name: "Tải lên" })).toBeDisabled();
  });

  it("given jobs that are over, when the page loads again, then it links to the trace", async () => {
    await openStudio("/studio/traces?job=1", {
      "GET /api/v1/traces": { items: [], next_cursor: null },
      "GET /api/v1/jobs/1": makeJob(1, "ingest", {
        result: TRACE_ID,
        next_job_id: 2,
      }),
      "GET /api/v1/jobs/2": makeJob(2, "probe"),
    });

    expect(
      await screen.findByRole("link", { name: "Mở báo cáo của trace" }),
    ).toHaveAttribute("href", TRACE_PATH);
  });

  it("given a job that failed, when the page shows it, then the reason is there", async () => {
    await openStudio("/studio/traces?job=1", {
      "GET /api/v1/traces": { items: [], next_cursor: null },
      "GET /api/v1/jobs/1": makeJob(1, "ingest", {
        state: "failed",
        error: {
          type: "/problems/input.invalid",
          title: "",
          status: 422,
          detail: "not a capture file",
          instance: "",
          code: "input.invalid",
        },
      }),
    });

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "not a capture file",
    );
  });
});

describe("Page of a trace", () => {
  it("given a report, when it opens, then the forecast leaves out clear messages", async () => {
    await openStudio(TRACE_PATH, TRACE_ANSWERS);

    // 6 with a key, 2 without a context, and 12 with the null algorithm.
    expect(
      await screen.findByText(/^8 trên 20 message NAS có bảo mật \(40%\)/),
    ).toBeVisible();
    expect(screen.getByText("394 trên 400")).toBeVisible();
  });

  it("given a trace that S2 did not read, when it opens, then the page says to wait", async () => {
    await openStudio(TRACE_PATH, {
      ...TRACE_ANSWERS,
      [`GET ${API_TRACE}/probe`]: Response.json({}, { status: 404 }),
    });

    expect(await screen.findByText(/chưa có báo cáo Probe/)).toBeVisible();
  });

  it("given a draft, when the person completes it and decodes, then the map goes out before the manifest", async () => {
    const saved = {
      topology: makeMap([]),
      saved_by: "lan",
      saved_at: "2026-12-30T10:00:00Z",
    };
    const { router, findBody, server } = await openStudio(TRACE_PATH, {
      ...TRACE_ANSWERS,
      [`PUT ${API_TRACE}/topology`]: { saved },
      [`POST ${API_TRACE}/manifests`]: makeJob(7, "probe", {
        state: "queued",
      }),
      "GET /api/v1/jobs/7": makeJob(7, "probe", { state: "running" }),
    });
    const table = await screen.findByRole("table", { name: "Topology Map" });
    // The address without a type comes first, with what the trace shows.
    const [, first] = within(table).getAllByRole("row");
    expect(first).toHaveTextContent("lý do một");

    await userEvent.click(
      screen.getByRole("button", { name: "Dùng sgw, pgw" }),
    );
    const name = screen.getByRole("textbox", {
      name: "Tên của node 10.0.0.9",
    });
    expect(screen.getByText("Hãy đặt tên")).toBeVisible();
    expect(screen.getByRole("button", { name: "Giải mã" })).toBeDisabled();
    await userEvent.type(name, "SPGW");
    await userEvent.type(
      screen.getByRole("textbox", { name: "Giao thức của cổng tcp/8080" }),
      "http2{Enter}",
    );
    await userEvent.click(screen.getByRole("button", { name: "Giải mã" }));

    await vi.waitFor(() => {
      expect(router.state.location.search).toBe("?job=7");
    });
    const nodes = [
      { name: "SPGW", type: ["sgw", "pgw"], addresses: ["10.0.0.9"] },
      { name: "MME", type: "mme", addresses: ["10.0.0.1"] },
    ];
    expect(findBody(`PUT ${API_TRACE}/topology`)).toEqual({ nodes });
    expect(findBody(`POST ${API_TRACE}/manifests`)).toEqual({
      nodes,
      key_ids: [],
      decode_as: ["tcp.port==8080,http2"],
    });
    const sent = server.listSent();
    expect(sent.indexOf(`PUT ${API_TRACE}/topology`)).toBeLessThan(
      sent.indexOf(`POST ${API_TRACE}/manifests`),
    );
    expect(await screen.findByText("Đang chạy")).toBeVisible();
  });

  it("given an older manifest, when the page opens, then its keys and rules are the first choice", async () => {
    const line = makeManifestLine();
    await openStudio(TRACE_PATH, {
      ...TRACE_ANSWERS,
      [`GET ${API_TRACE}/manifests`]: { items: [line], next_cursor: null },
      [`GET /api/v1/manifests/${encodeURIComponent(line.manifest_id)}`]: {
        manifest: {
          inputs: {
            profile: { decode_as: ["tcp.port==9090,http2"] },
            keys: [{ key_id: "lab-tls" }],
          },
        },
      },
    });

    expect(
      await screen.findByRole("textbox", { name: /Decode As/ }),
    ).toHaveValue("tcp.port==9090,http2");
    expect(screen.getByText("Key: lab-tls")).toBeVisible();
    expect(await screen.findByText("4g/3a × 1")).toBeVisible();
  });

  it("given a refusal, when the map is saved, then the reason of the API is there", async () => {
    await openStudio(TRACE_PATH, {
      ...TRACE_ANSWERS,
      [`PUT ${API_TRACE}/topology`]: Response.json(
        { code: "input.invalid", detail: "two nodes have the address" },
        { status: 422 },
      ),
    });

    await userEvent.click(
      await screen.findByRole("button", { name: "Lưu bản đồ" }),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "two nodes have the address",
    );
    expect(screen.getByText("Có thay đổi chưa lưu")).toBeVisible();
  });
});
