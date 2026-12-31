import type { QueryClient } from "@tanstack/react-query";

import { readJsonFile } from "./read-json-file";
import { StaticFileError } from "./static-file-error";
import type { ViewerDataSource } from "./viewer-data-source";

const SCHEMA_VERSION = 1;
// Parts of a path can come from the address bar, so `..` must not pass.
const PATH_PART = /^[A-Za-z0-9][A-Za-z0-9._-]*$/;

/** Reads the files of the static root (SAD-PSIM-001, B.7.4). */
export class StaticDataSource implements ViewerDataSource {
  readonly #root: URL;
  readonly #queryClient: QueryClient;
  readonly #openFiles: () => Promise<void>;

  /** `openFiles` runs before each request, for a proxy that needs a login. */
  constructor(
    root: URL,
    queryClient: QueryClient,
    openFiles: () => Promise<void> = () => Promise.resolve(),
  ) {
    this.#root = root;
    this.#queryClient = queryClient;
    this.#openFiles = openFiles;
  }

  readCurrent: ViewerDataSource["readCurrent"] = () =>
    this.#readFile("current.json", "no-cache");

  readEvidenceIndex: ViewerDataSource["readEvidenceIndex"] = () =>
    this.#readFile("evidence/index.json", "no-cache");

  readScenarioIndex: ViewerDataSource["readScenarioIndex"] = (contentRev) =>
    this.#readFixedFile(`scenario/${contentRev}/index.json`);

  readVariant: ViewerDataSource["readVariant"] = (contentRev, path) =>
    this.#readFixedFile(`scenario/${contentRev}/${path}`);

  readSpecEntry: ViewerDataSource["readSpecEntry"] = (contentRev, specKey) =>
    this.#readFixedFile(`spec/${contentRev}/${specKey}.json`);

  readPack: ViewerDataSource["readPack"] = (packId) =>
    this.#readFixedFile(`evidence/${packId}/pack.json`);

  readAnnotations: ViewerDataSource["readAnnotations"] = (packId) =>
    this.#readFixedFile(`evidence/${packId}/annotations.json`);

  readBindings: ViewerDataSource["readBindings"] = (packId) =>
    this.#readFixedFile(`evidence/${packId}/bindings.json`);

  readMessageDetail: ViewerDataSource["readMessageDetail"] = (
    packId,
    messageKey,
  ) => this.#readFixedFile(`evidence/${packId}/messages/${messageKey}.json`);

  /** Read a file that never changes, at most once in a session. */
  #readFixedFile<File extends object>(path: string): Promise<File> {
    return this.#queryClient.query({
      queryKey: ["static-file", this.#root.href, path],
      queryFn: () => this.#readFile<File>(path, "default"),
      staleTime: Infinity,
      gcTime: Infinity,
    });
  }

  /**
   * The pipeline checks each file against its schema when it writes it, so
   * the only check here is the version of the schema (E.1.3).
   */
  async #readFile<File extends object>(
    path: string,
    cache: RequestCache,
  ): Promise<File> {
    if (!path.split("/").every((part) => PATH_PART.test(part))) {
      throw new StaticFileError("broken", path);
    }
    await this.#openFiles();
    const file = await readJsonFile(new URL(path, this.#root), path, cache);
    const version = "schema_version" in file ? file.schema_version : null;
    if (version !== SCHEMA_VERSION) {
      const isNewer = typeof version === "number" && version > SCHEMA_VERSION;
      throw new StaticFileError(isNewer ? "newer" : "broken", path);
    }
    return file as File;
  }
}
