import {
  QueryClient,
  QueryClientProvider,
  useQuery,
} from "@tanstack/react-query";
import { useState } from "react";
import { Outlet } from "react-router";

import { type AppConfig, readAppConfig } from "../data/app-config";
import { PublicationContext, readPublication } from "../data/publication";
import { StaticDataSource } from "../data/static-data-source";
import { StaticFileError } from "../data/static-file-error";
import { useTranslation } from "../ui/messages";
import { AppHeader } from "./AppHeader";
import { ErrorMessage } from "./ErrorMessage";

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
  return (
    <QueryClientProvider client={queryClient}>
      <a className="skip-link" href="#main">
        {messages.skipToContent}
      </a>
      <AppHeader />
      <main id="main" tabIndex={-1}>
        <ConfiguredApp />
      </main>
    </QueryClientProvider>
  );
}

function ConfiguredApp() {
  const { messages } = useTranslation();
  const { data: config, error } = useQuery({
    queryKey: ["app-config"],
    queryFn: readAppConfig,
    staleTime: Infinity,
  });
  if (config) {
    return <PublishedApp config={config} />;
  }
  if (error) {
    return <ErrorMessage error={error} />;
  }
  return <p role="status">{messages.loading}</p>;
}

function PublishedApp({ config }: { config: AppConfig }) {
  const { messages } = useTranslation();
  // The query runs again when the person comes back to the browser tab, so
  // the page finds a new publication (E.1.3).
  const { data: publication, error } = useQuery({
    queryKey: ["publication", config.staticRoot.href],
    queryFn: ({ client }) =>
      readPublication(
        new StaticDataSource(config.staticRoot, client),
        __APP_VERSION__,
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
