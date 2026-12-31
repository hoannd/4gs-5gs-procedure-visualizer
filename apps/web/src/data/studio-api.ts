import type {
  Approval,
  BindingSetPage,
  BindingSetView,
  ContextPage,
  DetectionPage,
  InstancePage,
  JobView,
  ManifestPage,
  ManifestView,
  NewManifest,
  NewManualInstance,
  NewPublication,
  NewTopology,
  NewTrace,
  PackLine,
  PackPage,
  PersonView,
  ProbeView,
  ProcedureInstance,
  TimelinePage,
  TopologyView,
  TracePage,
  TraceView,
  Upload,
  UploadRequest,
} from "../schema/api.gen";
import type { MessageDetail } from "../schema/message-detail-1.gen";
import { type ApiClient, ApiError, isTemporary } from "./api-client";

// The types of the answers come from the OpenAPI document of the same
// release, so no answer is checked here again.

/** The pauses before the second try and those after it. */
const JOB_PAUSES_MS = [1_000, 2_000, 4_000];

/**
 * Ask for a job. After a lost answer nobody knows if the job is there, so
 * the request goes out again with the same key, and the API gives one job.
 */
async function startJob(
  api: ApiClient,
  path: string,
  body?: object,
): Promise<JobView> {
  const request = {
    method: "POST" as const,
    headers: { "Idempotency-Key": crypto.randomUUID() },
    ...(body && { body }),
  };
  for (const pause of JOB_PAUSES_MS) {
    try {
      return (await api.request(path, request)) as JobView;
    } catch (error) {
      if (!isTemporary(error)) {
        throw error;
      }
    }
    await new Promise((resolve) => setTimeout(resolve, pause));
  }
  return (await api.request(path, request)) as JobView;
}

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
  return startJob(api, path, manifest);
}

/** Queue S1 for complete uploads and return its job. S2 follows. */
export async function createTrace(
  api: ApiClient,
  trace: NewTrace,
): Promise<JobView> {
  return startJob(api, "traces", trace);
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

type Filters = Readonly<Record<string, string | number | null>>;

function addFilters(path: string, filters: Filters): string {
  const query = new URLSearchParams();
  for (const [name, value] of Object.entries(filters)) {
    if (value !== null && value !== "") {
      query.set(name, String(value));
    }
  }
  return `${path}?${query.toString()}`;
}

function buildManifestPath(manifestId: string, rest: string): string {
  return `manifests/${encodeURIComponent(manifestId)}/${rest}`;
}

function buildSetPath(bindingSetId: string, rest = ""): string {
  return `bindingsets/${encodeURIComponent(bindingSetId)}${rest}`;
}

/** The runs of S6 under a manifest, the newest first. */
export async function listDetections(
  api: ApiClient,
  manifestId: string,
  cursor: string | null,
): Promise<DetectionPage> {
  const path = buildPage(buildManifestPath(manifestId, "detections"), cursor);
  return (await api.request(path)) as DetectionPage;
}

/** Queue S6 with the signatures that are there now. */
export async function detectAgain(
  api: ApiClient,
  manifestId: string,
): Promise<JobView> {
  const path = buildManifestPath(manifestId, "detections");
  return startJob(api, path);
}

export interface UEFilter {
  correlation: string | null;
  identifier: string;
  interface: string;
}

export async function listUEs(
  api: ApiClient,
  manifestId: string,
  filter: UEFilter,
  cursor: string | null,
): Promise<ContextPage> {
  const path = addFilters(buildManifestPath(manifestId, "ues"), {
    limit: 50,
    cursor,
    ...filter,
  });
  return (await api.request(path)) as ContextPage;
}

export interface InstanceFilter {
  detection: string | null;
  variant: string;
  outcome: string;
  min_confidence: number;
}

export async function listInstances(
  api: ApiClient,
  manifestId: string,
  filter: InstanceFilter,
  cursor: string | null,
): Promise<InstancePage> {
  const path = addFilters(buildManifestPath(manifestId, "instances"), {
    limit: 50,
    cursor,
    ...filter,
  });
  return (await api.request(path)) as InstancePage;
}

export async function readInstance(
  api: ApiClient,
  instanceId: string,
): Promise<ProcedureInstance> {
  const path = `instances/${encodeURIComponent(instanceId)}`;
  return (await api.request(path)) as ProcedureInstance;
}

export interface TimelineFilter {
  interface: string;
  start: number | null;
  end: number | null;
}

export async function listTimeline(
  api: ApiClient,
  ueId: string,
  filter: TimelineFilter,
  cursor: string | null,
): Promise<TimelinePage> {
  const path = addFilters(`ues/${encodeURIComponent(ueId)}/timeline`, {
    limit: 200,
    cursor,
    ...filter,
  });
  return (await api.request(path)) as TimelinePage;
}

export async function createInstance(
  api: ApiClient,
  instance: NewManualInstance,
): Promise<ProcedureInstance> {
  return (await api.request("instances", {
    method: "POST",
    body: instance,
  })) as ProcedureInstance;
}

/** Queue S7 with the content that the viewers see now. S8 follows. */
export async function bindInstance(
  api: ApiClient,
  instanceId: string,
): Promise<JobView> {
  const path = `instances/${encodeURIComponent(instanceId)}/bindings`;
  return startJob(api, path);
}

export async function listBindingSets(
  api: ApiClient,
  cursor: string | null,
): Promise<BindingSetPage> {
  return (await api.request(
    buildPage("bindingsets", cursor),
  )) as BindingSetPage;
}

export async function readBindingSet(
  api: ApiClient,
  bindingSetId: string,
): Promise<BindingSetView> {
  return (await api.request(buildSetPath(bindingSetId))) as BindingSetView;
}

export async function submitBindingSet(
  api: ApiClient,
  bindingSetId: string,
): Promise<BindingSetView> {
  const path = buildSetPath(bindingSetId, "/submit");
  return (await api.request(path, { method: "POST" })) as BindingSetView;
}

export async function approveBindingSet(
  api: ApiClient,
  bindingSetId: string,
  approval: Approval,
): Promise<JobView> {
  const path = buildSetPath(bindingSetId, "/approve");
  return startJob(api, path, approval);
}

export async function returnBindingSet(
  api: ApiClient,
  bindingSetId: string,
  comment: string,
): Promise<JobView> {
  const path = buildSetPath(bindingSetId, "/return");
  return startJob(api, path, { comment });
}

/** A message that S8 read, with the real values of the trace. */
export async function readMessageDetail(
  api: ApiClient,
  manifestId: string,
  messageKey: string,
): Promise<MessageDetail> {
  const path = buildManifestPath(manifestId, `messages/${messageKey}`);
  return (await api.request(path)) as MessageDetail;
}

/** The packs that the person may know, of one trace or of all. */
export async function listPacks(
  api: ApiClient,
  traceId: string | null,
  cursor: string | null,
): Promise<PackPage> {
  const path = addFilters("packs", { limit: 50, cursor, trace: traceId });
  return (await api.request(path)) as PackPage;
}

/** All packs of a trace. There are few of them. */
export async function listTracePacks(
  api: ApiClient,
  traceId: string,
): Promise<PackLine[]> {
  const packs: PackLine[] = [];
  let cursor: string | null = null;
  do {
    const page: PackPage = await listPacks(api, traceId, cursor);
    packs.push(...page.items);
    cursor = page.next_cursor;
  } while (cursor !== null);
  return packs;
}

export async function readPack(
  api: ApiClient,
  packId: string,
): Promise<PackLine> {
  return (await api.request(`packs/${packId}`)) as PackLine;
}

/** A file of a pack that the viewers do not have to see yet. */
export async function readPackFile(
  api: ApiClient,
  packId: string,
  path: string,
): Promise<unknown> {
  return api.request(`evidence/${packId}/${path}`);
}

/** Queue one decision about a pack. */
export async function decidePack(
  api: ApiClient,
  packId: string,
  decision: "publish" | "withdraw" | "default",
  body?: NewPublication | { reason: string },
): Promise<JobView> {
  return startJob(api, `packs/${packId}/${decision}`, body);
}
