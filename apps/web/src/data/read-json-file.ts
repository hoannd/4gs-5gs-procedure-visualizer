import { LoginError } from "./login-error";
import { StaticFileError } from "./static-file-error";

async function fetchFile(
  url: URL,
  path: string,
  cache: RequestCache,
): Promise<Response> {
  let response: Response;
  try {
    response = await fetch(url, { cache });
  } catch {
    throw new StaticFileError("unreachable", path);
  }
  if (response.ok) {
    return response;
  }
  if (response.status === 401) {
    throw new LoginError("expired");
  }
  throw new StaticFileError(
    response.status >= 500 ? "unreachable" : "broken",
    path,
  );
}

/**
 * Read one JSON object. `path` is the name of the file in messages.
 *
 * A web server can answer an absent file with the root page of the
 * application and status 200, so text that is not JSON counts as absent.
 */
export async function readJsonFile(
  url: URL,
  path: string,
  cache: RequestCache = "default",
): Promise<object> {
  const response = await fetchFile(url, path, cache);
  let document: unknown;
  try {
    document = await response.json();
  } catch {
    throw new StaticFileError("broken", path);
  }
  if (typeof document !== "object" || document === null) {
    throw new StaticFileError("broken", path);
  }
  return document;
}
