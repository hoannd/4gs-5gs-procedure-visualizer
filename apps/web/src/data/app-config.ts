import type { LoginSettings } from "./login-session";
import { readJsonFile } from "./read-json-file";
import { StaticFileError } from "./static-file-error";

const CONFIG_FILE = "config.json";

const VIEWER_LOGIN = ["required", "open"];
const SPEC_DETAILS = ["full", "reference"];

/** What the operator sets without a new build (SAD-PSIM-001, E.1.6). */
export interface AppConfig {
  staticRoot: URL;
  /** Null in the static mode, and on a server without an OIDC server. */
  login: LoginSettings | null;
  /** Whether the proxy asks for a login before each published file. */
  isLoginRequired: boolean;
  /** False for a copy whose Spec Entries name the message without its IEs. */
  hasSpecIEs: boolean;
}

/** Read the configuration, which stands beside the root page. */
export async function readAppConfig(): Promise<AppConfig> {
  const base = new URL(import.meta.env.BASE_URL, document.baseURI);
  const file = new Map(
    Object.entries(
      await readJsonFile(new URL(CONFIG_FILE, base), CONFIG_FILE, "no-cache"),
    ),
  );
  // The proxy writes an empty text for a value that the operator did not set.
  const readText = (name: string): string => {
    const value: unknown = file.get(name) ?? "";
    if (typeof value !== "string") {
      throw new StaticFileError("broken", CONFIG_FILE);
    }
    return value;
  };
  const readAddress = (value: string): URL => {
    try {
      return new URL(value, base);
    } catch {
      throw new StaticFileError("broken", CONFIG_FILE);
    }
  };
  const readDirectory = (name: string): URL => {
    const value = readText(name);
    if (value === "") {
      throw new StaticFileError("broken", CONFIG_FILE);
    }
    return readAddress(value.replace(/\/*$/, "/"));
  };

  const viewerLogin = readText("viewer_login") || "open";
  if (!VIEWER_LOGIN.includes(viewerLogin)) {
    throw new StaticFileError("broken", CONFIG_FILE);
  }
  const specDetails = readText("spec_details") || "full";
  if (!SPEC_DETAILS.includes(specDetails)) {
    throw new StaticFileError("broken", CONFIG_FILE);
  }
  const isLoginRequired = viewerLogin === "required";
  const issuer = readText("oidc_issuer");
  return {
    staticRoot: readDirectory("static_root"),
    isLoginRequired,
    hasSpecIEs: specDetails === "full",
    login:
      issuer === ""
        ? null
        : {
            issuer: readAddress(issuer),
            clientId: readText("oidc_client_id"),
            apiRoot: readDirectory("api_root"),
            home: base,
            isRequired: isLoginRequired,
          },
  };
}
