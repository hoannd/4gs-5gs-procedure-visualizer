import { useQuery } from "@tanstack/react-query";

import { readAppConfig } from "../data/app-config";
import { LoginError } from "../data/login-error";
import { openLogin } from "../data/login-flow";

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
