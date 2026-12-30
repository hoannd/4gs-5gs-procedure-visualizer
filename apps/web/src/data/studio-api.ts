import type {
  JobView,
  ManifestPage,
  ManifestView,
  NewManifest,
  NewTopology,
  NewTrace,
  PersonView,
  ProbeView,
  TopologyView,
  TracePage,
  TraceView,
  Upload,
  UploadRequest,
} from "../schema/api.gen";
import { type ApiClient, ApiError } from "./api-client";

// The types of the answers come from the OpenAPI document of the same
// release, so no answer is checked here again.

function buildPage(path: string, cursor: string | null): string {
  const query = new URLSearchParams({ limit: "50" });
  if (cursor !== null) {
    query.set("cursor", cursor);
  }
  return `${path}?${query.toString()}`;
}

function buildTracePath(traceId: string, rest = ""): string {
  return `traces/${encodeURIComponent(traceId)}${rest}`;
}

export async function readPerson(api: ApiClient): Promise<PersonView> {
  return (await api.request("me")) as PersonView;
}

export async function listTraces(
  api: ApiClient,
  cursor: string | null,
): Promise<TracePage> {
  return (await api.request(buildPage("traces", cursor))) as TracePage;
}

export async function readTrace(
  api: ApiClient,
  traceId: string,
): Promise<TraceView> {
  return (await api.request(buildTracePath(traceId))) as TraceView;
}

/** Return null when S2 did not read the trace yet. */
export async function readProbe(
  api: ApiClient,
  traceId: string,
): Promise<ProbeView | null> {
  try {
    return (await api.request(buildTracePath(traceId, "/probe"))) as ProbeView;
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      return null;
    }
    throw error;
  }
}

export async function readTopology(
  api: ApiClient,
  traceId: string,
): Promise<TopologyView> {
  const path = buildTracePath(traceId, "/topology");
  return (await api.request(path)) as TopologyView;
}

export async function saveTopology(
  api: ApiClient,
  traceId: string,
  topology: NewTopology,
): Promise<TopologyView> {
  const path = buildTracePath(traceId, "/topology");
  return (await api.request(path, {
    method: "PUT",
    body: topology,
  })) as TopologyView;
}

export async function listManifests(
  api: ApiClient,
  traceId: string,
  cursor: string | null,
): Promise<ManifestPage> {
  const path = buildPage(buildTracePath(traceId, "/manifests"), cursor);
  return (await api.request(path)) as ManifestPage;
}

export async function readManifest(
  api: ApiClient,
  manifestId: string,
): Promise<ManifestView> {
  const path = `manifests/${encodeURIComponent(manifestId)}`;
  return (await api.request(path)) as ManifestView;
}

/** Queue S2 to S6 and return the first job. */
export async function createManifest(
  api: ApiClient,
  traceId: string,
  manifest: NewManifest,
): Promise<JobView> {
  const path = buildTracePath(traceId, "/manifests");
  return (await api.request(path, {
    method: "POST",
    body: manifest,
  })) as JobView;
}

/** Queue S1 for complete uploads and return its job. S2 follows. */
export async function createTrace(
  api: ApiClient,
  trace: NewTrace,
): Promise<JobView> {
  return (await api.request("traces", {
    method: "POST",
    body: trace,
  })) as JobView;
}

export async function startUpload(
  api: ApiClient,
  upload: UploadRequest,
  signal: AbortSignal,
): Promise<Upload> {
  return (await api.request("uploads", {
    method: "POST",
    body: upload,
    signal,
  })) as Upload;
}

export async function readUpload(
  api: ApiClient,
  uploadId: string,
  signal: AbortSignal,
): Promise<Upload> {
  return (await api.request(`uploads/${uploadId}`, { signal })) as Upload;
}

/** Add a part that starts at `offset`. */
export async function appendPart(
  api: ApiClient,
  uploadId: string,
  offset: number,
  part: Uint8Array,
  signal: AbortSignal,
): Promise<Upload> {
  return (await api.request(`uploads/${uploadId}`, {
    method: "PATCH",
    headers: { "Upload-Offset": String(offset) },
    body: part,
    signal,
  })) as Upload;
}

export function isOver(job: JobView): boolean {
  switch (job.state) {
    case "queued":
    case "running":
      return false;
    case "succeeded":
    case "failed":
    case "cancelled":
      return true;
  }
}

/** Tell whether no job of the chain can change any more. */
export function isChainOver(chain: readonly JobView[]): boolean {
  const last = chain.at(-1);
  return last !== undefined && isOver(last) && last.next_job_id == null;
}

/**
 * Read a job and those that follow it. `known` is the last answer: the jobs
 * in it that are over do not change.
 */
export async function readJobChain(
  api: ApiClient,
  firstJobId: number,
  known: readonly JobView[],
): Promise<JobView[]> {
  const chain: JobView[] = [];
  let jobId: number | null = firstJobId;
  while (jobId !== null) {
    const id: number = jobId;
    const job: JobView =
      known.find((item) => item.job_id === id && isOver(item)) ??
      ((await api.request(`jobs/${String(id)}`)) as JobView);
    chain.push(job);
    jobId = job.next_job_id ?? null;
  }
  return chain;
}
