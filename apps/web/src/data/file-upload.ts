import { sha256 } from "@noble/hashes/sha2.js";

import type { Upload } from "../schema/api.gen";
import { type ApiClient, ApiError, isTemporary } from "./api-client";
import { appendPart, readUpload, startUpload } from "./studio-api";

/** The API keeps a part in its memory and takes 16 MiB at most. */
export const PART_BYTES = 4 * 1024 ** 2;

// A connection that is dead without an error ends after this time.
const PART_LIMIT_MS = 5 * 60_000;
const FIRST_DELAY_MS = 1_000;
const LONGEST_DELAY_MS = 30_000;

/**
 * - `waiting`: the turn of the file did not come;
 * - `hashing`: the browser computes the SHA-256 of the file;
 * - `sending`: parts go out;
 * - `broken`: the connection is gone, and the upload starts again by itself;
 * - `complete`: the API has the file and its hash is right;
 * - `failed`: only the person can go on.
 */
export type UploadPhase =
  "waiting" | "hashing" | "sending" | "broken" | "complete" | "failed";

export interface UploadProgress {
  phase: UploadPhase;
  /** Bytes that the browser read, or that the API has. */
  done: number;
}

/**
 * Send one file in parts (SAD-PSIM-001, E.5.1). After a break the API tells
 * how much it has, and the upload goes on from there.
 */
export class FileUpload {
  readonly file: File;
  #progress: UploadProgress = { phase: "waiting", done: 0 };
  readonly #listeners = new Set<() => void>();
  #endPause: () => void = () => undefined;
  /** Stays after a failure, so a second `run` sends only the rest. */
  #uploadId: string | null = null;

  constructor(file: File) {
    this.file = file;
  }

  readonly getProgress = (): UploadProgress => this.#progress;

  readonly subscribe = (listener: () => void): (() => void) => {
    this.#listeners.add(listener);
    return () => this.#listeners.delete(listener);
  };

  /** Do not wait for the next try after a break. */
  readonly retryNow = (): void => {
    this.#endPause();
  };

  /** Send what the API does not have yet, and return the upload ID. */
  async run(api: ApiClient, signal: AbortSignal): Promise<string> {
    try {
      const first =
        this.#uploadId === null
          ? await this.#start(api, signal)
          : await this.#readState(api, this.#uploadId, signal);
      this.#uploadId = first.upload_id;
      const upload = await this.#send(api, first, signal);
      this.#show("complete", this.file.size);
      return upload.upload_id;
    } catch (error) {
      if (error instanceof ApiError && error.status !== 403) {
        // The API does not have the upload any more, or the file has changed.
        this.#uploadId = null;
      }
      this.#show("failed", this.#progress.done);
      throw error;
    }
  }

  async #start(api: ApiClient, signal: AbortSignal): Promise<Upload> {
    const hash = await this.#computeHash(signal);
    const { name, size } = this.file;
    return this.#repeat(signal, () =>
      startUpload(api, { name, size, sha256: hash }, signal),
    );
  }

  async #computeHash(signal: AbortSignal): Promise<string> {
    const hash = sha256.create();
    for (let start = 0; start < this.file.size; start += PART_BYTES) {
      signal.throwIfAborted();
      this.#show("hashing", start);
      hash.update(await this.#readPart(start));
    }
    return Array.from(hash.digest(), (byte) =>
      byte.toString(16).padStart(2, "0"),
    ).join("");
  }

  async #readPart(start: number): Promise<Uint8Array> {
    const part = this.file.slice(start, start + PART_BYTES);
    // The read stays out of the request. A file that is gone would look like
    // a lost connection there.
    return new Uint8Array(await part.arrayBuffer());
  }

  async #send(
    api: ApiClient,
    first: Upload,
    signal: AbortSignal,
  ): Promise<Upload> {
    let upload = first;
    let delay = FIRST_DELAY_MS;
    while (!upload.complete) {
      const { upload_id: id, received } = upload;
      this.#show("sending", received);
      const part = await this.#readPart(received);
      try {
        upload = await appendPart(
          api,
          id,
          received,
          part,
          AbortSignal.any([signal, AbortSignal.timeout(PART_LIMIT_MS)]),
        );
        delay = FIRST_DELAY_MS;
      } catch (error) {
        signal.throwIfAborted();
        if (!isLostPart(error)) {
          throw error;
        }
        this.#show("broken", received);
        await this.#pause(delay, signal);
        delay = Math.min(delay * 2, LONGEST_DELAY_MS);
        // The part can be there although its answer was lost.
        upload = await this.#readState(api, id, signal);
      }
    }
    return upload;
  }

  #readState(api: ApiClient, id: string, signal: AbortSignal): Promise<Upload> {
    return this.#repeat(signal, () => readUpload(api, id, signal));
  }

  /** Try a request again until there is a connection. */
  async #repeat<T>(signal: AbortSignal, send: () => Promise<T>): Promise<T> {
    let delay = FIRST_DELAY_MS;
    for (;;) {
      try {
        return await send();
      } catch (error) {
        signal.throwIfAborted();
        if (!isTemporary(error)) {
          throw error;
        }
        this.#show("broken", this.#progress.done);
        await this.#pause(delay, signal);
        delay = Math.min(delay * 2, LONGEST_DELAY_MS);
      }
    }
  }

  /** Wait. The end of the pause comes early when the network is back. */
  async #pause(delay: number, signal: AbortSignal): Promise<void> {
    await new Promise<void>((resolve) => {
      const timer = setTimeout(resolve, delay);
      this.#endPause = () => {
        clearTimeout(timer);
        resolve();
      };
      window.addEventListener("online", this.#endPause);
      signal.addEventListener("abort", this.#endPause);
    });
    window.removeEventListener("online", this.#endPause);
    signal.removeEventListener("abort", this.#endPause);
    this.#endPause = () => undefined;
    signal.throwIfAborted();
  }

  #show(phase: UploadPhase, done: number): void {
    this.#progress = { phase, done };
    for (const listener of this.#listeners) {
      listener();
    }
  }
}

/** Tell whether the API can say how to go on after this error. */
function isLostPart(error: unknown): boolean {
  return (
    isTemporary(error) ||
    // The part limit ended the request.
    (error instanceof DOMException && error.name === "TimeoutError") ||
    // The part before came although its answer did not.
    (error instanceof ApiError && error.status === 409)
  );
}
