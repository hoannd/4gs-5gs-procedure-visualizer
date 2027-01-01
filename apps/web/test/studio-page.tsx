// The first load of these pages can need longer than a query waits, so they
// load before the tests start.
import "../src/studio/StudioRoutes";

import { cleanup, render } from "@testing-library/react";
import { createBrowserRouter, RouterProvider } from "react-router";
import { expect, vi } from "vitest";

import { ROUTES } from "../src/app/routes";
import { openAddress } from "../src/data/open-address";
import { makeConfig, serveWithLogin } from "./oidc-server";

// A test file that uses this module mocks `../src/data/open-address`.

export type Answers = Record<string, unknown>;

/** Answer the API from a table. A `Response` is for a status. */
function answerFrom(answers: Answers) {
  const sent: { path: string; query: string; body: unknown }[] = [];
  const api = async (request: Request): Promise<Response> => {
    const { pathname, search } = new URL(request.url);
    const path = `${request.method} ${pathname}`;
    const text = await request.text();
    sent.push({
      path,
      query: search,
      body: text === "" ? null : JSON.parse(text),
    });
    const answer = answers[path];
    if (answer instanceof Response) return answer.clone();
    return answer === undefined
      ? Response.json({ code: "x", detail: path }, { status: 404 })
      : Response.json(answer);
  };
  const findLast = (path: string) =>
    sent.findLast((item) => item.path === path);
  const findBody = (path: string) => findLast(path)?.body;
  const findQuery = (path: string) =>
    new URLSearchParams(findLast(path)?.query ?? "");
  return { api, findBody, findQuery };
}

export function loadPage(path: string) {
  cleanup();
  window.history.replaceState(null, "", path);
  const router = createBrowserRouter(ROUTES);
  render(<RouterProvider router={router} />);
  return router;
}

/** Open a page as a person with a login. */
export async function openStudio(
  path: string,
  answers: Answers,
  roles = ["trace_custodian"],
) {
  const { api, findBody, findQuery } = answerFrom(answers);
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
  return { router, findBody, findQuery, server };
}
