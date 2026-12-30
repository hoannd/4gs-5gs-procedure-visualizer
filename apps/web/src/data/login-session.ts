import {
  allowInsecureRequests,
  type AuthorizationServer,
  type Client,
  getValidatedIdTokenClaims,
  None,
  processRefreshTokenResponse,
  refreshTokenGrantRequest,
  type TokenEndpointResponse,
} from "oauth4webapi";

import { LoginError } from "./login-error";

// A request must reach the server while its token is still good.
const MARGIN_MS = 30_000;

/** What the operator sets about the login. */
export interface LoginSettings {
  issuer: URL;
  clientId: string;
  apiRoot: URL;
  /** The address of the first page of the application. */
  home: URL;
  /** Whether the proxy asks for a login before each published file. */
  isRequired: boolean;
}

/** Only the developer machine has an OIDC server without HTTPS. */
export function isInsecure(settings: LoginSettings): boolean {
  return settings.issuer.protocol === "http:";
}

/** `fetch` throws this type when there is no answer. */
export function isNetworkFault(error: unknown): boolean {
  return error instanceof TypeError && !("code" in error);
}

/**
 * The login of one person. The tokens are only here, in the memory of the
 * page (SAD-PSIM-001, G.1.2). There is no timer: a page that nobody uses asks
 * for no new token, so the OIDC server can end its session.
 */
export class LoginSession {
  readonly userName: string;
  readonly #settings: LoginSettings;
  readonly #server: AuthorizationServer;
  readonly #client: Client;
  readonly #idToken: string | undefined;
  #tokens: TokenEndpointResponse;
  #expiresAt: number;
  #renewal: Promise<void> | null = null;
  /** The access token that the cookie of the files holds. */
  #opened: { token: string; done: Promise<void> } | null = null;

  constructor(
    settings: LoginSettings,
    server: AuthorizationServer,
    tokens: TokenEndpointResponse,
  ) {
    this.#settings = settings;
    this.#server = server;
    this.#client = { client_id: settings.clientId };
    this.#tokens = tokens;
    this.#expiresAt = getExpiry(tokens);
    this.#idToken = tokens.id_token;
    const claims = getValidatedIdTokenClaims(tokens);
    const name = claims?.preferred_username;
    this.userName = typeof name === "string" ? name : (claims?.sub ?? "");
  }

  /** Return a token for the API, a new one when the old one ends soon. */
  async getAccessToken(): Promise<string> {
    if (Date.now() > this.#expiresAt - MARGIN_MS) {
      // Many requests can start at once, and a refresh token can be good for
      // one use only.
      this.#renewal ??= this.#renew().finally(() => {
        this.#renewal = null;
      });
      await this.#renewal;
    }
    return this.#tokens.access_token;
  }

  /** Make sure that the proxy gives this browser the published files. */
  async openFiles(): Promise<void> {
    const token = await this.getAccessToken();
    if (this.#opened?.token !== token) {
      const opened = { token, done: this.#sendViewerSession("PUT", token) };
      this.#opened = opened;
      opened.done.catch(() => {
        if (this.#opened === opened) {
          this.#opened = null;
        }
      });
    }
    await this.#opened.done;
  }

  /** Take the files away. A cookie that stays ends with its token. */
  async closeFiles(): Promise<void> {
    try {
      await this.#sendViewerSession("DELETE", await this.getAccessToken());
    } catch {
      // The person wants to leave, so a fault must not stop that.
    }
  }

  /** Return the page of the OIDC server that ends its session. */
  buildLogoutAddress(home: URL): URL {
    if (this.#server.end_session_endpoint === undefined) {
      return home;
    }
    const address = new URL(this.#server.end_session_endpoint);
    address.searchParams.set("client_id", this.#client.client_id);
    address.searchParams.set("post_logout_redirect_uri", home.href);
    if (this.#idToken !== undefined) {
      address.searchParams.set("id_token_hint", this.#idToken);
    }
    return address;
  }

  async #renew(): Promise<void> {
    const refreshToken = this.#tokens.refresh_token;
    if (refreshToken === undefined) {
      throw new LoginError("expired");
    }
    try {
      const response = await refreshTokenGrantRequest(
        this.#server,
        this.#client,
        None(),
        refreshToken,
        { [allowInsecureRequests]: isInsecure(this.#settings) },
      );
      const tokens = await processRefreshTokenResponse(
        this.#server,
        this.#client,
        response,
      );
      // Some servers send no new refresh token, and the old one stays good.
      this.#tokens = { refresh_token: refreshToken, ...tokens };
      this.#expiresAt = getExpiry(tokens);
    } catch (error) {
      throw new LoginError(isNetworkFault(error) ? "unreachable" : "expired", {
        cause: error,
      });
    }
  }

  async #sendViewerSession(
    method: "PUT" | "DELETE",
    token: string,
  ): Promise<void> {
    let response: Response;
    try {
      response = await fetch(
        new URL("viewer-session", this.#settings.apiRoot),
        { method, headers: { Authorization: `Bearer ${token}` } },
      );
    } catch (error) {
      throw new LoginError("unreachable", { cause: error });
    }
    if (response.ok) {
      return;
    }
    switch (response.status) {
      case 401:
        throw new LoginError("expired");
      case 403:
        throw new LoginError("no-role");
      default:
        throw new LoginError("unreachable");
    }
  }
}

function getExpiry(tokens: TokenEndpointResponse): number {
  return Date.now() + (tokens.expires_in ?? 0) * 1000;
}
