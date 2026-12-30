import { vi } from "vitest";

import { serveStaticRoot } from "./static-root";

export const ISSUER = "http://localhost/auth/realms/psim";
const ENDPOINTS = `${ISSUER}/protocol/openid-connect`;

export function makeConfig(viewerLogin: "required" | "open") {
  return {
    static_root: "static/",
    api_root: "api/v1/",
    viewer_login: viewerLogin,
    oidc_issuer: ISSUER,
    oidc_client_id: "psim-web",
  };
}

function encode(part: object): string {
  return Buffer.from(JSON.stringify(part)).toString("base64url");
}

interface ServerOptions {
  config: object;
  /** Seconds that an access token lives. */
  lifetime?: number;
  /** Status of the API when the browser asks for the files. */
  sessionStatus?: number;
  isOffline?: boolean;
  /** Roles that the API finds in the token. */
  roles?: string[];
  /** Answers of the API to the other requests. */
  api?: (request: Request) => Promise<Response>;
}

interface SentRequest {
  path: string;
  /** The address of the page that sent it. */
  address: string;
  token: string | null;
  form: URLSearchParams;
}

/**
 * Answer for the proxy: the static files, the API and an OIDC server. The
 * library checks the claims of the ID token, but over HTTPS not its signature.
 */
export function serveWithLogin(options: ServerOptions) {
  const files = serveStaticRoot({ "config.json": options.config });
  const readFile = globalThis.fetch;
  const sent: SentRequest[] = [];
  // What the login page of the server got from the browser.
  const login = { nonce: "" };
  let count = 0;

  const answer = async (
    input: URL | string,
    init: RequestInit = {},
  ): Promise<Response> => {
    const url = new URL(input);
    if (url.pathname.startsWith("/static/") || url.pathname === "/config.json")
      return readFile(url, init);
    const { body } = init;
    sent.push({
      path: `${init.method ?? "GET"} ${url.pathname}`,
      address: window.location.href,
      token: new Headers(init.headers).get("authorization"),
      form: body instanceof URLSearchParams ? body : new URLSearchParams(),
    });
    if (url.pathname === "/api/v1/viewer-session") {
      return new Response(null, { status: options.sessionStatus ?? 204 });
    }
    if (url.pathname === "/api/v1/me") {
      const roles = options.roles ?? ["viewer"];
      return Response.json({ subject: "u1", name: "lan", roles });
    }
    if (options.api && url.pathname.startsWith("/api/v1/")) {
      return options.api(new Request(url, init));
    }
    if (options.isOffline) {
      throw new TypeError("Failed to fetch");
    }
    if (url.pathname.endsWith("/openid-configuration")) {
      return Response.json({
        issuer: ISSUER,
        authorization_endpoint: `${ENDPOINTS}/auth`,
        token_endpoint: `${ENDPOINTS}/token`,
        end_session_endpoint: `${ENDPOINTS}/logout`,
      });
    }
    count += 1;
    const now = Math.floor(Date.now() / 1000);
    const claims = {
      iss: ISSUER,
      aud: "psim-web",
      sub: "u1",
      iat: now,
      exp: now + 300,
      nonce: login.nonce,
      preferred_username: "lan",
    };
    return Response.json({
      access_token: `access-${String(count)}`,
      refresh_token: `refresh-${String(count)}`,
      id_token: `${encode({ alg: "RS256" })}.${encode(claims)}.c2ln`,
      token_type: "Bearer",
      expires_in: options.lifetime ?? 300,
    });
  };
  vi.stubGlobal("fetch", vi.fn(answer));
  return {
    login,
    listFiles: files.listPaths,
    listSent: () => sent.map(({ path }) => path),
    findSent: (path: string) => sent.filter((item) => item.path === path),
  };
}
