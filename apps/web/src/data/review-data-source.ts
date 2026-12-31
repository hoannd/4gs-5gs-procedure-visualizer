import type { BindingSetView } from "../schema/api.gen";
import type {
  BindingsDocument,
  IndexedPack,
  PackBinding,
} from "../schema/evidence-pack-1.gen";
import type { MessageDetail } from "../schema/message-detail-1.gen";
import { type ApiClient, ApiError } from "./api-client";
import type { StaticDataSource } from "./static-data-source";
import { StaticFileError } from "./static-file-error";
import { readMessageDetail, readPackFile } from "./studio-api";
import type { ViewerDataSource } from "./viewer-data-source";

/** The scenario and the spec come from the static root, as for a viewer. */
type EvidenceSource = Pick<
  ViewerDataSource,
  "readBindings" | "readMessageDetail"
>;

function combine(
  files: StaticDataSource,
  evidence: EvidenceSource,
): ViewerDataSource {
  return {
    readCurrent: files.readCurrent,
    readEvidenceIndex: files.readEvidenceIndex,
    readScenarioIndex: files.readScenarioIndex,
    readVariant: files.readVariant,
    readSpecEntry: files.readSpecEntry,
    ...evidence,
  };
}

/** The popup knows the errors of files, so an error of the API becomes one. */
async function readAsFile<File>(
  path: string,
  request: Promise<File>,
): Promise<File> {
  try {
    return await request;
  } catch (error) {
    if (error instanceof ApiError) {
      throw new StaticFileError(
        error.status === null || error.status >= 500 ? "unreachable" : "broken",
        path,
        { cause: error },
      );
    }
    throw error;
  }
}

/** Bindings before the review, with the real values of the trace. */
export function makeBindingSetSource(
  api: ApiClient,
  files: StaticDataSource,
  set: BindingSetView,
): ViewerDataSource {
  const document = buildBindings(set);
  return combine(files, {
    readBindings: () => Promise.resolve(document),
    readMessageDetail: (_, messageKey) =>
      readAsFile(
        messageKey,
        readMessageDetail(api, set.manifest_id, messageKey),
      ),
  });
}

/** A pack in the Evidence Store, which the viewers do not see yet. */
export function makePackSource(
  api: ApiClient,
  files: StaticDataSource,
): ViewerDataSource {
  return combine(files, {
    readBindings: async (packId) => {
      // The audit log notes an opening of a raw pack when this file is read.
      await readPackFile(api, packId, "pack.json");
      return (await readPackFile(
        api,
        packId,
        "bindings.json",
      )) as BindingsDocument;
    },
    readMessageDetail: async (packId, messageKey) => {
      const path = `messages/${messageKey}.json`;
      const detail = await readAsFile(path, readPackFile(api, packId, path));
      return detail as MessageDetail;
    },
  });
}

function buildBindings(set: BindingSetView): BindingsDocument {
  const bindings = set.bindings.map((item): PackBinding => ({
    step: item.step_id,
    state: item.state,
    message_keys: item.message_keys,
    method: item.method,
    confidence: item.confidence,
    decode_quality: item.decode_quality ?? null,
    reason: item.reason ?? null,
  }));
  return {
    schema_version: 1,
    pack_id: set.binding_set_id,
    roles: set.roles,
    bindings,
  };
}

/** What the page of a scenario needs to know about the bindings. */
export function describeBindingSet(set: BindingSetView): IndexedPack {
  return {
    pack_id: set.binding_set_id,
    outcome: set.instance.outcome,
    privacy_profile: "raw",
    content_rev: set.content_rev,
    counts: {},
  };
}
