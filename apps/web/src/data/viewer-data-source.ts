import type {
  BuiltVariant,
  CurrentPublication,
  ScenarioIndex,
} from "../schema/built-content-1.gen";
import type {
  AnnotationsDocument,
  BindingsDocument,
  EvidenceIndex,
  EvidencePack,
} from "../schema/evidence-pack-1.gen";
import type { MessageDetail } from "../schema/message-detail-1.gen";
import type { SpecEntry } from "../schema/spec-entry-1.gen";

/**
 * The files that the Viewer reads (SAD-PSIM-001, table B7-2). A component
 * does not know whether they come from the static root or from the API.
 *
 * Each method throws a `StaticFileError` when it cannot return the file.
 */
export interface ViewerDataSource {
  readCurrent(): Promise<CurrentPublication>;
  readEvidenceIndex(): Promise<EvidenceIndex>;
  readScenarioIndex(contentRev: string): Promise<ScenarioIndex>;
  /** `path` is the field `path` of the variant in the scenario index. */
  readVariant(contentRev: string, path: string): Promise<BuiltVariant>;
  readSpecEntry(contentRev: string, specKey: string): Promise<SpecEntry>;
  /** `null` for bindings that nobody approved yet. They are not a pack. */
  readPack(packId: string): Promise<EvidencePack | null>;
  /** Only for a pack whose `files` name `annotations.json`. */
  readAnnotations(packId: string): Promise<AnnotationsDocument>;
  readBindings(packId: string): Promise<BindingsDocument>;
  readMessageDetail(packId: string, messageKey: string): Promise<MessageDetail>;
}
