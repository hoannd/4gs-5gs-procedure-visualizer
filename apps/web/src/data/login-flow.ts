import {
  allowInsecureRequests,
  type AuthorizationServer,
  authorizationCodeGrantRequest,
  calculatePKCECodeChallenge,
  type Client,
  discoveryRequest,
  generateRandomCodeVerifier,
  generateRandomNonce,
  generateRandomState,
  None,
  processAuthorizationCodeResponse,
  processDiscoveryResponse,
  validateAuthResponse,
} from "oauth4webapi";

import { LoginError } from "./login-error";
import {
  isInsecure,
  isNetworkFault,
  LoginSession,
  type LoginSettings,
} from "./login-session";
import { openAddress } from "./open-address";

/** The path that the OIDC server sends the browser back to. */
export const CALLBACK_PATH = "login/callback";

const ATTEMPT_KEY = "psim-login-attempt";
// Tells after a reload that this tab had a login. It is not a token.
const HINT_KEY = "psim-login-hint";

export interface LoginResult {
  /** Null for a person who reads without a login. */
  session: LoginSession | null;
  /** The page that was open before the login. */
  returnTo: string;
}

/**
 * What the browser must know when it comes back. The code verifier is of no
 * use without the code, and both work only once.
 */
interface LoginAttempt {
  state: string;
  nonce: string;
  codeVerifier: string;
  returnTo: string;
  isSilent: boolean;
}

/**
 * Open the login of this page. A token lives only in the memory of the page,
 * so after a reload the OIDC server gives a new one, without a question while
 * its own session lives. The promise stays open when the browser leaves.
 */
export async function openLogin(settings: LoginSettings): Promise<LoginResult> {
  if (window.location.pathname === getCallback(settings).pathname) {
    const attempt = takeAttempt();
    if (attempt !== null) {
      return finishLogin(settings, attempt);
    }
  }
  const hadLogin = sessionStorage.getItem(HINT_KEY) !== null;
  if (settings.isRequired) {
    return startLogin(settings, { isSilent: false });
  }
  if (hadLogin) {
    try {
      return await startLogin(settings, { isSilent: true });
    } catch {
      // Without the OIDC server, a person can still read (E.1.6).
    }
  }
  return { session: null, returnTo: "/" };
}

/** Send the browser to the login page of the OIDC server. */
export async function startLogin(
  settings: LoginSettings,
  { isSilent }: { isSilent: boolean },
): Promise<never> {
  const server = await discoverServer(settings);
  if (server.authorization_endpoint === undefined) {
    throw new LoginError("refused");
  }
  const { pathname, search } = window.location;
  const isCallback = pathname === getCallback(settings).pathname;
  const attempt: LoginAttempt = {
    state: generateRandomState(),
    nonce: generateRandomNonce(),
    codeVerifier: generateRandomCodeVerifier(),
    // One slash only: two would name another server.
    returnTo: isCallback ? "/" : (pathname + search).replace(/^\/+/, "/"),
    isSilent,
  };
  const address = new URL(server.authorization_endpoint);
  const parameters = {
    client_id: settings.clientId,
    redirect_uri: getCallback(settings).href,
    response_type: "code",
    scope: "openid",
    state: attempt.state,
    nonce: attempt.nonce,
    code_challenge: await calculatePKCECodeChallenge(attempt.codeVerifier),
    code_challenge_method: "S256",
    ...(isSilent && { prompt: "none" }),
  };
  for (const [name, value] of Object.entries(parameters)) {
    address.searchParams.set(name, value);
  }
  sessionStorage.setItem(ATTEMPT_KEY, JSON.stringify(attempt));
  openAddress(address);
  return new Promise<never>(() => undefined);
}

/** End the login here and at the OIDC server. */
export async function endLogin(
  settings: LoginSettings,
  session: LoginSession,
): Promise<void> {
  sessionStorage.removeItem(HINT_KEY);
  await session.closeFiles();
  openAddress(session.buildLogoutAddress(settings.home));
}

async function finishLogin(
  settings: LoginSettings,
  attempt: LoginAttempt,
): Promise<LoginResult> {
  const answer = new URL(window.location.href);
  // The requests below name this address as their origin in `Referer`, and a
  // server writes that into its log. The code must not be there.
  window.history.replaceState(window.history.state, "", answer.pathname);
  const server = await discoverServer(settings);
  const client: Client = { client_id: settings.clientId };
  try {
    const code = validateAuthResponse(server, client, answer, attempt.state);
    const response = await authorizationCodeGrantRequest(
      server,
      client,
      None(),
      code,
      getCallback(settings).href,
      attempt.codeVerifier,
      { [allowInsecureRequests]: isInsecure(settings) },
    );
    const tokens = await processAuthorizationCodeResponse(
      server,
      client,
      response,
      { expectedNonce: attempt.nonce, requireIdToken: true },
    );
    sessionStorage.setItem(HINT_KEY, "1");
    return {
      session: new LoginSession(settings, server, tokens),
      returnTo: attempt.returnTo,
    };
  } catch (error) {
    sessionStorage.removeItem(HINT_KEY);
    if (attempt.isSilent) {
      // Nobody asked for this login, and the person can still read.
      return { session: null, returnTo: attempt.returnTo };
    }
    throw new LoginError(isNetworkFault(error) ? "unreachable" : "refused", {
      cause: error,
    });
  }
}

async function discoverServer(
  settings: LoginSettings,
): Promise<AuthorizationServer> {
  try {
    const response = await discoveryRequest(settings.issuer, {
      [allowInsecureRequests]: isInsecure(settings),
    });
    return await processDiscoveryResponse(settings.issuer, response);
  } catch (error) {
    throw new LoginError("unreachable", { cause: error });
  }
}

function getCallback(settings: LoginSettings): URL {
  return new URL(CALLBACK_PATH, settings.home);
}

/** Read the attempt and remove it, because it is good only once. */
function takeAttempt(): LoginAttempt | null {
  const text = sessionStorage.getItem(ATTEMPT_KEY);
  sessionStorage.removeItem(ATTEMPT_KEY);
  // Only `startLogin` writes this key.
  return text === null ? null : (JSON.parse(text) as LoginAttempt);
}
