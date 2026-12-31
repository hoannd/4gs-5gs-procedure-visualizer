import { skipToken, useQuery } from "@tanstack/react-query";
import { useMemo } from "react";

import { ApiClient } from "../data/api-client";
import { readAppConfig } from "../data/app-config";
import { LoginError } from "../data/login-error";
import { openLogin } from "../data/login-flow";
import { readPerson } from "../data/studio-api";

/** The configuration of the operator. It never changes in an open page. */
export function useAppConfig() {
  return useQuery({
    queryKey: ["app-config"],
    queryFn: readAppConfig,
    staleTime: Infinity,
    gcTime: Infinity,
  });
}

/** The login of this page. The header and the page share it. */
export function useLogin() {
  const { data: config } = useAppConfig();
  return useQuery({
    queryKey: ["login"],
    queryFn: () => {
      if (config?.login) {
        return openLogin(config.login);
      }
      if (config?.isLoginRequired) {
        throw new LoginError("unconfigured");
      }
      return { session: null, returnTo: "/" };
    },
    enabled: config !== undefined,
    structuralSharing: false,
    staleTime: Infinity,
    gcTime: Infinity,
    // The code of a login is good only once.
    retry: false,
    // Only a reload starts a login that failed again.
    refetchOnReconnect: false,
    refetchOnWindowFocus: false,
    refetchOnMount: false,
    retryOnMount: false,
  });
}

/** The API in the name of the person, or null without a login. */
export function useOwnApi(): ApiClient | null {
  const { data: config } = useAppConfig();
  const { data: login } = useLogin();
  const settings = config?.login;
  const session = login?.session;
  return useMemo(
    () =>
      settings && session ? new ApiClient(settings.apiRoot, session) : null,
    [settings, session],
  );
}

/** The first page of Studio for this person, or null. The API protects it. */
export function useStudioStart(): string | null {
  const api = useOwnApi();
  const { data: person } = useQuery({
    queryKey: ["person"],
    queryFn: api ? () => readPerson(api) : skipToken,
    staleTime: Infinity,
  });
  const roles = person?.roles ?? [];
  // A reviewer who sends no traces starts with the work that waits.
  return roles.includes("trace_custodian")
    ? "/studio/traces"
    : roles.includes("reviewer")
      ? "/studio/reviews"
      : null;
}
