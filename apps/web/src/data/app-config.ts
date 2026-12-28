import { readJsonFile } from "./read-json-file";
import { StaticFileError } from "./static-file-error";

const CONFIG_FILE = "config.json";

/** What the operator sets without a new build (SAD-PSIM-001, E.1.6). */
export interface AppConfig {
  staticRoot: URL;
}

/** Read the configuration, which stands beside the root page. */
export async function readAppConfig(): Promise<AppConfig> {
  const base = new URL(import.meta.env.BASE_URL, document.baseURI);
  const file = await readJsonFile(
    new URL(CONFIG_FILE, base),
    CONFIG_FILE,
    "no-cache",
  );
  if (!("static_root" in file) || typeof file.static_root !== "string") {
    throw new StaticFileError("broken", CONFIG_FILE);
  }
  const root = file.static_root.replace(/\/*$/, "/");
  return { staticRoot: new URL(root, base) };
}
