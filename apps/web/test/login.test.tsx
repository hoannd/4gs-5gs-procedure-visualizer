import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createBrowserRouter, RouterProvider } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ROUTES } from "../src/app/routes";
import { openAddress } from "../src/data/open-address";
import { makeConfig, serveWithLogin } from "./oidc-server";

vi.mock("../src/data/open-address");
const TOKEN_PATH = "POST /auth/realms/psim/protocol/openid-connect/token";
const SESSION_PATH = "PUT /api/v1/viewer-session";

/** Load a page as the browser does: only its storage stays. */
function loadPage(path: string) {
  // The page before must not change the address of this one.
  cleanup();
  window.history.replaceState(null, "", path);
  const router = createBrowserRouter(ROUTES);
  render(<RouterProvider router={router} />);
  return router;
}

/** Wait until the browser leaves for the OIDC server. */
async function waitForDeparture(): Promise<URL> {
  await vi.waitFor(() => {
    expect(openAddress).toHaveBeenCalled();
  });
  const address = vi.mocked(openAddress).mock.lastCall?.[0];
  vi.mocked(openAddress).mockClear();
  if (address === undefined) throw new Error("no address");
  return address;
}

/** Come back from the login page with the answer of the server. */
function comeBack(departure: URL, answer: Record<string, string>) {
  const state = departure.searchParams.get("state") ?? "";
  const query = new URLSearchParams({ state, ...answer });
  return loadPage(`/login/callback?${query.toString()}`);
}

async function logIn(server: ReturnType<typeof serveWithLogin>, path: string) {
  loadPage(path);
  const departure = await waitForDeparture();
  server.login.nonce = departure.searchParams.get("nonce") ?? "";
  return comeBack(departure, { code: "c1" });
}

beforeEach(() => {
  vi.mocked(openAddress).mockReset();
  sessionStorage.clear();
});

describe("Required login", () => {
  it("given no login, when a page opens, then the browser goes to the login with PKCE", async () => {
    const server = serveWithLogin({ config: makeConfig("required") });
    loadPage("/s/4g/3a/main?step=s2");

    const { pathname, searchParams } = await waitForDeparture();

    expect(pathname).toBe("/auth/realms/psim/protocol/openid-connect/auth");
    expect(Object.fromEntries(searchParams)).toMatchObject({
      client_id: "psim-web",
      response_type: "code",
      code_challenge_method: "S256",
      redirect_uri: "http://localhost:3000/login/callback",
    });
    expect(searchParams.get("code_challenge")).toMatch(/^[\w-]{43}$/);
    expect(searchParams.has("prompt")).toBe(false);
    expect(server.listFiles()).toEqual(["/config.json"]);
  });

  it("given a login, when it ends, then the page before it opens with its files", async () => {
    const server = serveWithLogin({ config: makeConfig("required") });

    const router = await logIn(server, "/s/4g/3a/main?step=s2");

    expect(await screen.findByRole("link", { name: /^2/ })).toHaveAttribute(
      "aria-current",
      "step",
    );
    const { pathname, search } = router.state.location;
    expect(pathname + search).toBe("/s/4g/3a/main?step=s2");
    expect(screen.getByText("lan")).toBeVisible();
    const [exchange] = server.findSent(TOKEN_PATH);
    // A request tells the address of the page, so the code must be gone.
    expect(exchange?.address).toBe("http://localhost:3000/login/callback");
    expect(exchange?.form.get("code_verifier")).toMatch(/^[\w-]{43}$/);
    // Many files need one session only.
    expect(server.findSent(SESSION_PATH).map(({ token }) => token)).toEqual([
      "Bearer access-1",
    ]);
  });

  it("given a login, when the page shows, then no token is in the storage", async () => {
    const server = serveWithLogin({ config: makeConfig("required") });
    await logIn(server, "/h/4g?case=3");
    await screen.findByRole("link", { name: /4g\/3a/ });

    const stored = JSON.stringify([
      Object.entries(sessionStorage),
      Object.entries(localStorage),
    ]);

    expect(stored).not.toMatch(/access-|refresh-|eyJ/);
  });

  it("given a token that ends soon, when files are read, then a new one opens them", async () => {
    const server = serveWithLogin({
      config: makeConfig("required"),
      lifetime: 1,
    });

    await logIn(server, "/h/4g?case=3");
    await screen.findByRole("link", { name: /4g\/3a/ });

    const renewals = server
      .findSent(TOKEN_PATH)
      .map(({ form }) => form.get("refresh_token"));
    expect(renewals.slice(0, 2)).toEqual([null, "refresh-1"]);
    // No refresh token goes out twice.
    expect(new Set(renewals).size).toBe(renewals.length);
    // The header asks the API for the roles, which takes a token too.
    expect(server.findSent(SESSION_PATH)[0]?.token).toMatch(
      /^Bearer access-[23]$/,
    );
  });

  it.each([
    [{ code: "c1", state: "wrong" }, "không thành công"],
    [{ error: "access_denied" }, "không thành công"],
  ])(
    "given the answer %j, when it comes, then an error and no second departure",
    async (answer, text) => {
      serveWithLogin({ config: makeConfig("required") });
      loadPage("/h/4g");
      const departure = await waitForDeparture();

      comeBack(departure, answer);

      expect(await screen.findByRole("alert")).toHaveTextContent(text);
      expect(openAddress).not.toHaveBeenCalled();
    },
  );

  it("given a wrong nonce, when the token comes, then it is refused", async () => {
    serveWithLogin({ config: makeConfig("required") });
    loadPage("/h/4g");

    comeBack(await waitForDeparture(), { code: "c1" });

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "không thành công",
    );
  });

  it.each([
    [403, "chưa có vai nào"],
    [401, "Phiên đăng nhập đã hết"],
    [503, "không trả lời"],
  ])(
    "given the API answers %i, when files are asked, then the page tells why",
    async (sessionStatus, text) => {
      const server = serveWithLogin({
        config: makeConfig("required"),
        sessionStatus,
      });

      await logIn(server, "/h/4g");

      expect(await screen.findByRole("alert")).toHaveTextContent(text);
      expect(server.listFiles().at(-1)).toBe("/config.json");
      // A person without a role can leave and take another account.
      expect(screen.getByRole("button", { name: "Đăng xuất" })).toBeVisible();
    },
  );

  it("given no OIDC server, when a page opens, then it tells the administrator", async () => {
    serveWithLogin({
      config: { ...makeConfig("required"), oidc_issuer: "" },
    });
    loadPage("/h/4g");

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "chưa có dịch vụ đăng nhập",
    );
  });

  it("given a login, when the person logs out, then both sessions end", async () => {
    const server = serveWithLogin({ config: makeConfig("required") });
    await logIn(server, "/h/4g");

    await userEvent.click(
      await screen.findByRole("button", { name: "Đăng xuất" }),
    );

    const address = await waitForDeparture();
    expect(address.pathname).toMatch(/\/logout$/);
    expect(address.searchParams.get("post_logout_redirect_uri")).toBe(
      "http://localhost:3000/",
    );
    expect(server.listSent()).toContain("DELETE /api/v1/viewer-session");
    expect(sessionStorage).toHaveLength(0);
  });
});

describe("Open files", () => {
  it("given no login, when a page opens, then it shows and has a login button", async () => {
    const server = serveWithLogin({ config: makeConfig("open") });
    loadPage("/h/4g?case=3");
    await screen.findByRole("link", { name: /4g\/3a/ });
    expect(openAddress).not.toHaveBeenCalled();

    await userEvent.click(screen.getByRole("button", { name: "Đăng nhập" }));

    const departure = await waitForDeparture();
    expect(departure.searchParams.has("prompt")).toBe(false);
    expect(server.findSent(SESSION_PATH)).toEqual([]);
  });

  it("given a tab with a login, when it loads again, then it asks without a page", async () => {
    const server = serveWithLogin({ config: makeConfig("open") });
    loadPage("/h/4g");
    await userEvent.click(
      await screen.findByRole("button", { name: "Đăng nhập" }),
    );
    const first = await waitForDeparture();
    server.login.nonce = first.searchParams.get("nonce") ?? "";
    comeBack(first, { code: "c1" });
    expect(await screen.findByText("lan")).toBeVisible();

    loadPage("/h/5g");
    const second = await waitForDeparture();
    expect(second.searchParams.get("prompt")).toBe("none");
    const router = comeBack(second, { error: "login_required" });

    // The session at the OIDC server is over, but the files are open.
    expect(
      await screen.findByRole("button", { name: "Đăng nhập" }),
    ).toBeVisible();
    await vi.waitFor(() => {
      expect(router.state.location.pathname).toBe("/h/5g");
    });
  });

  it("given an OIDC server that is down, when a page opens, then it still shows", async () => {
    sessionStorage.setItem("psim-login-hint", "1");
    serveWithLogin({ config: makeConfig("open"), isOffline: true });
    loadPage("/h/4g?case=3");

    expect(await screen.findByRole("link", { name: /4g\/3a/ })).toBeVisible();
    await userEvent.click(screen.getByRole("button", { name: "Đăng nhập" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("không trả lời");
  });
});
