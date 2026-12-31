// Made from schemas/evidence-pack-1.json by `npm run schema`. Do not edit.

export type HttpsPsimExampleSchemasEvidencePack1Json = unknown;
/**
 * Who wrote the first text of an annotation.
 */
export type AnnotationOrigin = "human" | "ai_draft";
/**
 * How the message of a step was found (table C8-2).
 */
export type BindingMethod =
  | "anchor"
  | "typed"
  | "typed_first"
  | "typed_weak"
  | "positional"
  | "window"
  | "manual"
  | "none";
/**
 * Evidence that a step has (table B5-4).
 */
export type BindingState = "BOUND" | "BOUND_MULTI" | "CIPHERED" | "NO_PACKET";
/**
 * Whether the dissector read the whole PDU (B.5.3).
 */
export type DecodeQuality = "full" | "partial";
/**
 * How an Evidence Pack shows subscriber data (table C9-3).
 */
export type PrivacyProfile = "raw" | "pseudonymized";
/**
 * Origin of a trace. It decides which AI model may read it (AD-18).
 */
export type TraceClass = "real" | "lab";
/**
 * Life cycle of a closed Evidence Pack.
 */
export type PackStatus = "approved" | "published" | "superseded" | "withdrawn";

/**
 * The file `annotations.json`.
 */
export interface AnnotationsDocument {
  schema_version: 1;
  pack_id: string;
  annotations: PackAnnotation[];
}
/**
 * One accepted annotation of a pack.
 */
export interface PackAnnotation {
  target: string;
  origin: AnnotationOrigin;
  author: string;
  accepted_by?: string | null;
  text: string;
}
/**
 * Number of steps in each state.
 */
export interface BindingCounts {
  BOUND: number;
  BOUND_MULTI: number;
  CIPHERED: number;
  NO_PACKET: number;
  [k: string]: number;
}
/**
 * The file `bindings.json`.
 */
export interface BindingsDocument {
  schema_version: 1;
  pack_id: string;
  roles: {
    [k: string]: string;
  };
  bindings: PackBinding[];
}
/**
 * Binding of one step in `bindings.json`.
 */
export interface PackBinding {
  step: string;
  state: BindingState;
  message_keys: string[];
  decode_quality?: DecodeQuality | null;
  method: BindingMethod;
  confidence: number;
  reason?: string | null;
  alternatives?: string[];
  /**
   * @minItems 1
   */
  hidden_connections?: [HiddenConnection, ...HiddenConnection[]];
  carried?: boolean;
  reviewed_by?: string | null;
}
/**
 * What is known about TLS data that nobody can read (table C3-13).
 *
 * The two ends are nodes of the Topology Map.
 */
export interface HiddenConnection {
  client: string;
  server: string;
  server_name?: string;
  version?: string;
  records?: number;
  size?: number;
}
/**
 * The file `evidence/index.json`.
 */
export interface EvidenceIndex {
  schema_version: 1;
  version: number;
  variants: {
    [k: string]: VariantPacks;
  };
}
/**
 * All published packs of one variant.
 */
export interface VariantPacks {
  default: string | null;
  packs: IndexedPack[];
}
/**
 * Entry of a published pack in the index.
 */
export interface IndexedPack {
  pack_id: string;
  outcome: string;
  privacy_profile: PrivacyProfile;
  content_rev: string;
  status?: "published" | "superseded";
  label?: string;
  counts: {
    [k: string]: number;
  };
}
/**
 * The file `pack.json`.
 */
export interface EvidencePack {
  schema_version: 1;
  pack_id: string;
  variant: string;
  instance_id: string;
  outcome: string;
  content_rev: string;
  manifest_id: string;
  wireshark?: string;
  trace_id12: string;
  trace_class?: TraceClass;
  privacy_profile: PrivacyProfile;
  status: PackStatus;
  supersedes?: string | null;
  prepared_by: string;
  approved_by: string;
  approved_at: string;
  counts: BindingCounts;
  files: PackFile[];
}
/**
 * Hash of one file of the pack.
 */
export interface PackFile {
  path: string;
  sha256: string;
}
