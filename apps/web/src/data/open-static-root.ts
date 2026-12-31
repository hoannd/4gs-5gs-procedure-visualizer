import type { QueryClient } from "@tanstack/react-query";

import type { AppConfig } from "./app-config";
import { LoginError } from "./login-error";
import type { LoginSession } from "./login-session";
import { StaticDataSource } from "./static-data-source";

/** The published files, with the login that the proxy asks for. */
export function openStaticRoot(
  config: AppConfig,
  session: LoginSession | null,
  client: QueryClient,
): StaticDataSource {
  return new StaticDataSource(
    config.staticRoot,
    client,
    config.isLoginRequired
      ? () => session?.openFiles() ?? Promise.reject(new LoginError("expired"))
      : undefined,
  );
}
