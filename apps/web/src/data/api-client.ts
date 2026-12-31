import { createContext, use } from "react";

import type { Problem } from "../schema/api.gen";
import { LoginError } from "./login-error";
import type { LoginSession } from "./login-session";

/**
 * Why the API did not do what a page asked (SAD-PSIM-001, B.7.6). Without a
 * status there was no answer, so nobody knows if the API did the work.
 */
export class ApiError extends Error {
  readonly status: number | null;
  /** Programs read this word. It is empty when the answer has none. */
  readonly code: string;

  constructor(
    status: number | null,
    code: string,
    detail: string,
    options?: ErrorOptions,
  ) {
    super(detail, options);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

/** A person sends too many requests. */
export const TOO_MANY_REQUESTS = 429;
/** The disk of the server is full, and only an administrator can help. */
export const STORAGE_FULL = 507;

/** Tell whether the same request can succeed a moment later. */
export function isTemporary(error: unknown): boolean {
  return error instanceof ApiError
    ? error.status === null ||
        error.status === TOO_MANY_REQUESTS ||
        (error.status >= 500 && error.status !== STORAGE_FULL)
    : error instanceof LoginError && error.problem === "unreachable";
}

interface ApiRequest {
  method?: "GET" | "POST" | "PUT" | "PATCH";
  /** An object goes out as JSON, and bytes go out as they are. */
  body?: object;
  headers?: Record<string, string>;
  signal?: AbortSignal;
}

/** Requests to the API in the name of one person. */
export class ApiClient {
  readonly #root: URL;
  readonly #session: Pick<LoginSession, "getAccessToken">;

  constructor(root: URL, session: Pick<LoginSession, "getAccessToken">) {
    this.#root = root;
    this.#session = session;
  }

  /** Send a request, and return the document of the answer. */
  async request(path: string, options: ApiRequest = {}): Promise<unknown> {
    const { method = "GET", body, signal } = options;
    const headers = new Headers(options.headers);
    headers.set(
      "Authorization",
      `Bearer ${await this.#session.getAccessToken()}`,
    );
    const init: RequestInit = { method, headers, cache: "no-store" };
    if (signal) {
      init.signal = signal;
    }
    if (body instanceof Uint8Array) {
      headers.set("Content-Type", "application/octet-stream");
      init.body = body as Uint8Array<ArrayBuffer>;
    } else if (body !== undefined) {
      headers.set("Content-Type", "application/json");
      init.body = JSON.stringify(body);
    }
    let response: Response;
    let document: unknown;
    try {
      response = await fetch(new URL(path, this.#root), init);
      document = await response.json().catch((error: unknown) => {
        // The proxy answers without JSON. A lost connection is another case.
        if (error instanceof SyntaxError) return null;
        throw error;
      });
    } catch (error) {
      // The caller stopped the request, so this is no fault of the network.
      signal?.throwIfAborted();
      throw new ApiError(null, "", "the API gives no answer", {
        cause: error,
      });
    }
    if (response.ok && document !== null) {
      return document;
    }
    if (response.status === 401) {
      throw new LoginError("expired");
    }
    const problem = (document ?? {}) as Partial<Problem>;
    throw new ApiError(
      // A page in place of a document comes from a server that is not ready.
      response.ok ? null : response.status,
      problem.code ?? "",
      problem.detail ?? response.statusText,
    );
  }
}

export const ApiContext = createContext<ApiClient | null>(null);

/** Return the API of the person, or null without a login. */
export function useApiClient(): ApiClient | null {
  return use(ApiContext);
}
