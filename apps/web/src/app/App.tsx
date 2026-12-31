import {
  QueryClient,
  QueryClientProvider,
  useQuery,
} from "@tanstack/react-query";
import { useRef, useState } from "react";
import { Outlet } from "react-router";

import { ApiContext } from "../data/api-client";
import type { AppConfig } from "../data/app-config";
import { LoginError } from "../data/login-error";
import type { LoginSession } from "../data/login-session";
import { PublicationContext, readPublication } from "../data/publication";
import { StaticDataSource } from "../data/static-data-source";
import { StaticFileError } from "../data/static-file-error";
import { useTranslation } from "../ui/messages";
import { AppHeader } from "./AppHeader";
import { ErrorMessage } from "./ErrorMessage";
import { useAppConfig, useLogin, useOwnApi } from "./use-login";

function createQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        // Only a lost connection can be better a moment later.
        retry: (failureCount, error) =>
          failureCount < 1 &&
          error instanceof StaticFileError &&
          error.problem === "unreachable",
      },
    },
  });
}

/** The frame of every page: header, start-up and errors. */
export function App() {
  const [queryClient] = useState(createQueryClient);
  const { messages } = useTranslation();
  const main = useRef<HTMLElement>(null);
  return (
    <QueryClientProvider client={queryClient}>
      <a
        className="skip-link"
        href="#main"
        onClick={(event) => {
          // After a number sign, the router would look for a page "main".
          event.preventDefault();
          main.current?.focus();
        }}
      >
        {messages.skipToContent}
      </a>
      <AppHeader />
      <main ref={main} id="main" tabIndex={-1}>
        <ConfiguredApp />
      </main>
    </QueryClientProvider>
  );
}

function ConfiguredApp() {
  const { messages } = useTranslation();
  const { data: config, error: configError } = useAppConfig();
  const { data: login, error: loginError } = useLogin();
  const api = useOwnApi();
  if (config && login) {
    return (
      <ApiContext value={api}>
        <Outlet />
      </ApiContext>
    );
  }
  const error = configError ?? loginError;
  if (error) {
    return <ErrorMessage error={error} />;
  }
  return <p role="status">{messages.loading}</p>;
}

/**
 * The frame of the Viewer pages, which need a publication. Studio does not:
 * on a new server, it makes the first one.
 */
export function PublishedPages() {
  const { data: config } = useAppConfig();
  const { data: login } = useLogin();
  // `ConfiguredApp` shows this page only when it has both.
  return (
    config && login && <PublishedApp config={config} session={login.session} />
  );
}

interface PublishedAppProps {
  config: AppConfig;
  session: LoginSession | null;
}

function PublishedApp({ config, session }: PublishedAppProps) {
  const { messages } = useTranslation();
  // The query runs again when the person comes back to the browser tab, so
  // the page finds a new publication (E.1.3).
  const { data: publication, error } = useQuery({
    queryKey: ["publication", config.staticRoot.href],
    queryFn: ({ client }) =>
      readPublication(
        new StaticDataSource(
          config.staticRoot,
          client,
          config.isLoginRequired
            ? () =>
                session?.openFiles() ??
                Promise.reject(new LoginError("expired"))
            : undefined,
        ),
        __APP_VERSION__,
        config.hasSpecIEs,
      ),
    structuralSharing: false,
  });
  // A failed second read keeps the page, except when the page is too old.
  const isTooOld =
    error instanceof StaticFileError && error.problem === "newer";
  if (publication && !isTooOld) {
    return (
      <PublicationContext value={publication}>
        <Outlet />
      </PublicationContext>
    );
  }
  if (error) {
    return <ErrorMessage error={error} />;
  }
  return <p role="status">{messages.loading}</p>;
}
