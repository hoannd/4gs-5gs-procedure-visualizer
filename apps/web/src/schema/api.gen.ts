// Made from apps/api/openapi.json by `npm run schema`. Do not edit.

/**
 * Questions that the reviewer answers, in the order of table C8-5.
 */
export type ReviewCheck =
  | "variant"
  | "weak_bindings"
  | "roles"
  | "missing_packets"
  | "nas_algorithms"
  | "annotations"
  | "privacy_profile"
  | "outcome";
/**
 * How an Evidence Pack shows subscriber data (table C9-3).
 */
export type PrivacyProfile = "raw" | "pseudonymized";
/**
 * Where the review of a binding set is (figure C8-2).
 */
export type ReviewState = "submitted" | "returned" | "approved";
/**
 * Why a Procedure Instance ended (figure C7-1).
 */
export type ClosingReason =
  "end" | "failure" | "window" | "trace_end" | "new_start";
/**
 * Who found a Procedure Instance.
 */
export type InstanceOrigin = "detected" | "manual";
/**
 * Evidence that a step has (table B5-4).
 */
export type BindingState = "BOUND" | "BOUND_MULTI" | "CIPHERED" | "NO_PACKET";
/**
 * Whether the dissector read the whole PDU (B.5.3).
 */
export type DecodeQuality = "full" | "partial";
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
 * Life cycle of the review of a binding (figure B5-2).
 */
export type ReviewStatus = "draft" | "approved" | "published" | "superseded";
/**
 * System of a NAS security context.
 */
export type RadioSystem = "eps" | "5gs";
/**
 * How the NAS algorithm is known.
 */
export type AlgorithmSource = "smc" | "declared" | "verified" | "inferred";
/**
 * How S1 got the clock offset of a capture point (C.2.2).
 */
export type ClockSource = "reference" | "declared" | "estimated" | "unknown";
/**
 * What a trace shows (decision Q6 of the SAD).
 */
export type InputKind = "one_case" | "long_trace";
/**
 * Stages S1 to S9 of the pipeline. The value is the `psim` command.
 */
export type Stage =
  | "ingest"
  | "probe"
  | "decipher"
  | "index"
  | "correlate"
  | "detect"
  | "bind"
  | "detail"
  | "publish";
/**
 * State of a job in the queue.
 */
export type JobState =
  "queued" | "running" | "succeeded" | "failed" | "cancelled";
/**
 * Origin of a trace. It decides which AI model may read it (AD-18).
 */
export type TraceClass = "real" | "lab";
/**
 * Kind of a key in the Key Store (table C3-12).
 */
export type KeyKind =
  "sim" | "kasme" | "kamf" | "knas" | "tls_keylog" | "ikev2" | "esp";
export type JsonValue = unknown;
/**
 * Life cycle of a closed Evidence Pack.
 */
export type PackStatus = "approved" | "published" | "superseded" | "withdrawn";
/**
 * Role of a user (G.1.2).
 */
export type Role =
  "viewer" | "content_author" | "trace_custodian" | "reviewer" | "admin";
/**
 * Protocol that has the port numbers.
 */
export type PsimCore_Model_TraceReports__Transport = "sctp" | "udp" | "tcp";
/**
 * State of a TLS connection before and after decryption.
 */
export type TLSState =
  | "decryptable"
  | "no_handshake"
  | "no_secret"
  | "failed"
  | "decrypted"
  | "cleartext";
/**
 * Why nobody can read a TLS connection (table E4-6).
 */
export type TLSReason =
  | "tls_no_handshake"
  | "tls_no_client_hello"
  | "tls_no_secret"
  | "tls_verify_failed";
/**
 * Whether the trace decides the type of a node.
 */
export type SuggestionState =
  "suggested" | "several_types" | "relay" | "uncertain" | "no_hint";
/**
 * Transport layer that carried a message.
 */
export type PsimCore_Model_MessageRecord__Transport =
  "sctp" | "udp" | "tcp" | "none";
/**
 * Role of a message in its transaction.
 */
export type MessageKind = "request" | "response" | "reject" | "indication";
/**
 * Meaning of the cause for the transaction.
 */
export type CauseClass = "accept" | "reject";
/**
 * Whether the payload of a message can be read.
 */
export type CipherState = "plain" | "deciphered" | "ciphered";
/**
 * Why the content of a message is not known.
 */
export type CipheredReason =
  "nas_no_key" | "nas_no_context" | "nas_fragmented" | "nas_partly_ciphered";
/**
 * Remark on the quality of one record.
 */
export type MessageFlag =
  | "malformed"
  | "truncated"
  | "unreassembled"
  | "retrans"
  | "hpack_missing"
  | "multi_ue"
  | "unknown_ie";
/**
 * Kinds of rules (table C6-3), and those about the life of a value.
 *
 * `expire` and `replace` end a value, and `assign` starts a new one.
 */
export type LinkRuleKind =
  | "same_message"
  | "request_response"
  | "addressed"
  | "shared_value"
  | "adjacent"
  | "expire"
  | "replace"
  | "assign";
/**
 * A weak link never joins two UE Contexts.
 */
export type LinkStrength = "strong" | "weak";
/**
 * Life cycle of a trace in the Trace Vault (figure C1-2).
 */
export type TraceStatus =
  "uploaded" | "ingested" | "decoded" | "archived" | "purged";

export interface ApiBodies {
  [k: string]: never;
}
/**
 * What the reviewer looked at.
 */
export interface Approval {
  checks: ReviewCheck[];
  confirmed_steps?: string[];
  privacy_profile?: PrivacyProfile;
  raw_reason?: string | null;
}
/**
 * Some binding sets, the one that waits longest first.
 */
export interface BindingSetPage {
  items: BindingSetLine[];
  next_cursor: string | null;
}
/**
 * A binding set in the list of the reviewer.
 */
export interface BindingSetLine {
  binding_set_id: string;
  trace_id: string;
  variant_key: string;
  outcome: string;
  review: BindingReview;
  steps_to_confirm: number;
}
/**
 * The last review of the bindings of an instance to one content.
 *
 * The audit log has the steps before that.
 */
export interface BindingReview {
  instance_id: string;
  content_rev: string;
  state: ReviewState;
  prepared_by: ReviewPerson;
  submitted_at: string;
  decided_by?: ReviewPerson | null;
  decided_at?: string | null;
  comment?: string | null;
  confirmed_steps?: string[];
}
/**
 * Who took a step of the review.
 */
export interface ReviewPerson {
  subject: string;
  name?: string | null;
}
/**
 * The bindings of an instance, and the facts for their review.
 */
export interface BindingSetView {
  binding_set_id: string;
  trace_id: string;
  manifest_id: string;
  instance: ProcedureInstance;
  content_rev: string;
  review: BindingReview | null;
  bindings: Binding[];
  steps_to_confirm: {
    [k: string]: string;
  };
  roles: {
    [k: string]: string;
  };
  missing_packets: {
    [k: string]: string;
  };
  nas_contexts: NASContextReport[];
}
/**
 * One run of a signature (table C7-8).
 */
export interface ProcedureInstance {
  instance_id: string;
  detection_rev: string;
  ue_id: string;
  family: string;
  signature_id: string;
  variant_key: string;
  alternatives?: VariantScore[];
  outcome: string;
  confidence: InstanceConfidence;
  t_start: number;
  t_end: number;
  message_keys: MatchedMessage[];
  coverage: InterfaceCoverage;
  ciphered_count: number;
  parent?: string | null;
  children?: string[];
  closed_by: ClosingReason | null;
  origin: InstanceOrigin;
}
/**
 * Another variant of the family that also fits the messages.
 */
export interface VariantScore {
  variant_key: string;
  score: number;
}
/**
 * Score of a Procedure Instance and its four parts (table C7-5).
 */
export interface InstanceConfidence {
  score: number;
  completeness: number;
  ending: number;
  classification: number;
  linking: number;
}
/**
 * A message and the condition of the signature that it met.
 */
export interface MatchedMessage {
  message_key: string;
  ref: string;
}
/**
 * Interfaces of the signature that the trace has or does not have.
 */
export interface InterfaceCoverage {
  present: string[];
  absent: string[];
  hidden_messages?: number;
}
/**
 * Link between a step and its messages, with the state of its review.
 */
export interface Binding {
  instance_id: string;
  step_id: string;
  content_rev: string;
  state: BindingState;
  message_keys: string[];
  alternatives?: string[];
  hidden_connections?: HiddenConnection[];
  decode_quality?: DecodeQuality | null;
  method: BindingMethod;
  confidence: number;
  reason?: string | null;
  review_status?: ReviewStatus;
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
 * Result of one NAS security context.
 */
export interface NASContextReport {
  context: string;
  ue_ref: string;
  rat: RadioSystem;
  ciphering: string;
  integrity?: string;
  source: AlgorithmSource;
  key_id?: string | null;
  first_frame?: number;
  last_frame?: number;
  deciphered: number;
  ciphered: number;
  ciphered_reasons?: {
    [k: string]: number;
  };
}
/**
 * Some UEs of a correlation, in the order of their numbers.
 */
export interface ContextPage {
  correlation: CorrelationRun;
  items: UEContext[];
  next_cursor: string | null;
}
/**
 * The file `correlation.json`: one correlation of a Message Index.
 */
export interface CorrelationRun {
  schema_version: 1;
  correlation_rev: string;
  inputs: CorrelationInputs;
  quality: CorrelationCounts;
}
/**
 * Block `inputs`, the only source of `correlation_rev`.
 */
export interface CorrelationInputs {
  manifest_id: string;
  link_rules_rev: string;
  engine_rev: number;
  manual_links: ManualLink[];
}
/**
 * A link that the Trace Custodian made by hand.
 */
export interface ManualLink {
  message_key: string;
  /**
   * A permanent identifier, or the key of a message that belongs to the UE
   */
  ue: string;
}
/**
 * Quality of a correlation.
 */
export interface CorrelationCounts {
  contexts: number;
  orphan_messages: number;
  correlation_conflicts: number;
  [k: string]: number;
}
/**
 * One UE in one correlation (table C6-6).
 */
export interface UEContext {
  ue_id: string;
  correlation_rev: string;
  identifiers: UEIdentifier[];
  first_ts: number;
  last_ts: number;
  interfaces: {
    [k: string]: number;
  };
  merged_from?: string[];
  conflicts?: string[];
}
/**
 * An identifier of a UE and the time in which it is valid (C.6.1).
 */
export interface UEIdentifier {
  kind: string;
  value: string;
  scope?: string | null;
  valid_from: number;
  valid_to: number;
  evidence_key: string;
}
/**
 * Some runs of S6, the newest one first.
 */
export interface DetectionPage {
  items: DetectionLine[];
  next_cursor: string | null;
}
/**
 * One run of S6 in the list of a manifest.
 */
export interface DetectionLine {
  detection_rev: string;
  correlation_rev: string;
  signature_rev: string;
  detected_at: string | null;
  is_current: boolean;
  variants: {
    [k: string]: number;
  };
}
/**
 * Some instances of a detection, in the order of `psim detect`.
 */
export interface InstancePage {
  trace_id: string;
  detection: DetectionRun;
  input_kind: InputKind;
  proposed: string | null;
  items: RankedInstanceView[];
  next_cursor: string | null;
}
/**
 * The file `detection.json`: one detection on a correlation.
 */
export interface DetectionRun {
  schema_version: 1;
  detection_rev: string;
  inputs: DetectionInputs;
  quality: DetectionCounts;
}
/**
 * Block `inputs`, the only source of `detection_rev`.
 */
export interface DetectionInputs {
  correlation_rev: string;
  signature_rev: string;
  engine_rev: number;
  overrides: {
    [k: string]: string;
  };
}
/**
 * Quality of a detection.
 */
export interface DetectionCounts {
  instances: number;
  incomplete: number;
  [k: string]: number;
}
/**
 * An instance and its place in its variant, from 1.
 */
export interface RankedInstanceView {
  instance: ProcedureInstance;
  rank: number;
  expected_steps: number | null;
  partial_messages: number;
}
/**
 * A job as a client sees it.
 */
export interface JobView {
  job_id: number;
  stage: Stage;
  state: JobState;
  attempts: number;
  trace_id: string | null;
  result?: string | null;
  next_job_id?: number | null;
  error?: Problem | null;
}
/**
 * Body of each answer with an error.
 */
export interface Problem {
  type: string;
  title: string;
  status: number;
  detail: string;
  instance: string;
  code: string;
  retryable?: boolean;
  job_id?: number | null;
  errors?: FieldProblem[];
}
/**
 * One wrong field of a request. The value stays out.
 */
export interface FieldProblem {
  field: string;
  reason: string;
}
/**
 * Some manifests of a trace, the newest one first.
 */
export interface ManifestPage {
  items: ManifestLine[];
  next_cursor: string | null;
}
/**
 * A manifest in the list of its trace, and what it gave.
 */
export interface ManifestLine {
  manifest_id: string;
  created_by: string;
  created_at: string;
  topology_rev: string;
  wireshark: string;
  deciphered: number | null;
  ciphered: number | null;
  detection_rev: string | null;
  signature_rev: string | null;
  variants: {
    [k: string]: number;
  };
}
/**
 * A manifest and the runs whose results the lists show.
 */
export interface ManifestView {
  manifest: DecodeManifest;
  correlation: CorrelationRun | null;
  detection: DetectionRun | null;
}
/**
 * The file `manifest.json`. It has inputs only, no result (AD-20).
 */
export interface DecodeManifest {
  schema_version: 1;
  manifest_id: string;
  inputs: DecodeInputs;
}
/**
 * Block `inputs`, the only source of `manifest_id`.
 */
export interface DecodeInputs {
  trace_id: string;
  trace_class: TraceClass;
  tools: DecodeTools;
  profile: DissectionProfile;
  user_plane_filter: string;
  keys: KeyReference[];
  nas_declared: DeclaredNASSecurity[];
  adapter_rev: string;
  topology_rev: string;
}
/**
 * Versions of all programs that change the result.
 */
export interface DecodeTools {
  wireshark: WiresharkVersion;
  nas_decipher: NASDecipherVersion;
  engine_rev: number;
}
/**
 * Pinned version of the dissectors.
 */
export interface WiresharkVersion {
  version: string;
  source_sha256: string;
}
/**
 * Pinned versions of the tool that deciphers NAS.
 */
export interface NASDecipherVersion {
  version: string;
  pycrate: string;
  cryptomobile: string;
}
/**
 * Profile of the dissectors, with each preference that is not default.
 */
export interface DissectionProfile {
  hash: string;
  preferences: {
    [k: string]: string;
  };
  decode_as: string[];
}
/**
 * A key that the decoding used. The value of the key is never here.
 */
export interface KeyReference {
  key_id: string;
  kind: KeyKind;
  scope: {
    [k: string]: JsonValue;
  };
}
/**
 * Algorithms that the Trace Custodian declared by hand (C.3.2).
 */
export interface DeclaredNASSecurity {
  context: string;
  ciphering: string;
  integrity?: string;
}
/**
 * The choices of a person for a new Decode Manifest.
 */
export interface NewManifest {
  nodes: NewNode[];
  key_ids?: string[];
  decode_as?: string[];
}
/**
 * One node of the Topology Map.
 */
export interface NewNode {
  name: string;
  type: string | string[];
  group?: string | null;
  addresses: string[];
}
/**
 * What a person saw in the timeline of a UE.
 */
export interface NewManualInstance {
  ue_id: string;
  variant_key: string;
  t_start: number;
  t_end: number;
  outcome?: string;
  content_rev?: string | null;
}
/**
 * How the viewers see the pack.
 */
export interface NewPublication {
  label?: string | null;
  make_default?: boolean;
}
/**
 * The nodes that a person gives for a trace.
 */
export interface NewTopology {
  nodes: NewNode[];
}
/**
 * The files of one capture session.
 */
export interface NewTrace {
  trace_class: TraceClass;
  files: NewTraceFile[];
  clock_offsets_ns?: {
    [k: string]: number;
  };
}
/**
 * A complete upload, and the name of its capture point.
 */
export interface NewTraceFile {
  upload_id: string;
  capture_point: string;
}
/**
 * A pack, and how the viewers see it.
 */
export interface PackLine {
  pack: CatalogedPack;
  trace_id: string;
  variant_key: string | null;
  outcome: string | null;
  label: string | null;
  is_default: boolean;
}
/**
 * Row of an Evidence Pack. `pack.json` in the store has the rest.
 */
export interface CatalogedPack {
  pack_id: string;
  instance_id: string;
  content_rev: string;
  manifest_id: string;
  schema_version: 1;
  privacy_profile: PrivacyProfile;
  status: PackStatus;
  supersedes?: string | null;
  prepared_by: string;
  approved_by: string;
  approved_at: string;
}
/**
 * Some packs, the one with the last approval first.
 */
export interface PackPage {
  items: PackLine[];
  next_cursor: string | null;
}
/**
 * The person behind a token, as PSIM knows this person.
 */
export interface PersonView {
  subject: string;
  name: string | null;
  roles: Role[];
}
/**
 * What S1 and the last job of S2 found in a trace.
 */
export interface ProbeView {
  ingest: IngestReport;
  report: ProbeReport;
  topology_draft: TopologyDraft;
}
/**
 * The file `ingest-report.json`: result of S1.
 */
export interface IngestReport {
  schema_version: 1;
  trace_id: string;
  ingest_key: string;
  user_plane_filter: string;
  /**
   * @minItems 1
   */
  files: [IngestedFile, ...IngestedFile[]];
}
/**
 * One uploaded file and its part of the merged trace.
 */
export interface IngestedFile {
  name: string;
  capture_point: string;
  sha256: string;
  clock_offset_ns: number;
  clock_source?: ClockSource;
  clock_compared_with?: string | null;
  common_packets?: number;
  interface_ids: number[];
  packets: number;
  kept_packets: number;
  cut_packets: number;
}
/**
 * The file `probe-report.json`: result of S2.
 */
export interface ProbeReport {
  schema_version: 1;
  inputs: ProbeInputs;
  protocols: ProtocolReport[];
  unknown_ports: UnknownPortReport[];
  nas: NASContextReport[];
  nas_without_context: number;
  tls: TLSConnectionReport[];
}
/**
 * All inputs that change the Probe report.
 */
export interface ProbeInputs {
  trace_id: string;
  wireshark: WiresharkVersion;
  key_ids: string[];
  rules_rev: string;
  engine_rev: number;
}
/**
 * A signalling protocol on one port of the network functions.
 */
export interface ProtocolReport {
  protocol: string;
  transport: PsimCore_Model_TraceReports__Transport;
  port: number;
  frames: number;
  messages: number;
}
/**
 * A port with data that no dissector reads (table E5-2).
 */
export interface UnknownPortReport {
  transport: PsimCore_Model_TraceReports__Transport;
  port: number;
  frames: number;
}
/**
 * Result of one TLS connection.
 */
export interface TLSConnectionReport {
  stream: number;
  client: string;
  server: string;
  sni?: string;
  version?: string;
  state: TLSState;
  reason?: TLSReason;
  interface?: string;
  activity?: TLSActivity[];
}
/**
 * A time in which a TLS connection carried data, without a long pause.
 */
export interface TLSActivity {
  first_ts: number;
  last_ts: number;
  frames: number;
  records?: number;
  size?: number;
}
/**
 * The file `topology-draft.json`. It is not a Topology Map yet.
 */
export interface TopologyDraft {
  schema_version: 1;
  inputs: TopologyDraftInputs;
  nodes: NodeSuggestion[];
  known_types?: string[];
}
/**
 * All inputs that change the draft.
 */
export interface TopologyDraftInputs {
  trace_id: string;
  probe_key: string;
  rules_rev: string;
  draft_rev: number;
}
/**
 * One address of the trace. A person confirms the type or gives it.
 */
export interface NodeSuggestion {
  address: string;
  state: SuggestionState;
  type?: string;
  hints: ObservedHint[];
}
/**
 * One rule that fits the node.
 */
export interface ObservedHint {
  /**
   * @minItems 1
   */
  types: [string, ...string[]];
  reason: {
    vi: string;
    [k: string]: string;
  };
  observations: number;
  is_relayed: boolean;
}
/**
 * Some messages of a UE, in the order of time.
 */
export interface TimelinePage {
  items: LinkedMessageView[];
  next_cursor: string | null;
}
/**
 * A message of a UE, and the rule that linked it.
 */
export interface LinkedMessageView {
  message: MessageRecord;
  link: LinkRuleKind | null;
  strength: LinkStrength | null;
}
/**
 * One PDU in normal form. It has no tree of IEs.
 */
export interface MessageRecord {
  frame: number;
  sub: number;
  parent_sub?: number | null;
  parent_frame?: number;
  /**
   * Nanoseconds since the epoch
   */
  ts: number;
  capture_point?: number;
  src_ip?: string | null;
  dst_ip?: string | null;
  src_port?: number | null;
  dst_port?: number | null;
  transport: PsimCore_Model_MessageRecord__Transport;
  conn_id?: string | null;
  src_node?: string | null;
  dst_node?: string | null;
  interface?: string | null;
  protocol: string;
  msg_type: string;
  msg_name?: string;
  msg_code?: string | null;
  kind: MessageKind;
  ids?: MessageIdentifier[];
  txn?: string | null;
  cause?: string | null;
  cause_class?: CauseClass | null;
  attrs?: {
    [k: string]: string;
  };
  cipher_state: CipherState;
  cipher_reason?: CipheredReason;
  decode_quality: DecodeQuality;
  flags?: MessageFlag[];
  dup_of?: string | null;
  retrans_of?: string | null;
  body_frame?: number | null;
  body_sub?: number;
  len?: number;
}
/**
 * One identifier of a UE, a session or a node in a message.
 */
export interface MessageIdentifier {
  kind: string;
  value: string;
  role?: string | null;
  scope?: string | null;
}
/**
 * The saved Topology Map. None until a person saves one.
 */
export interface TopologyView {
  saved: SavedTopology | null;
}
/**
 * The Topology Map that a person edits, before a manifest has it.
 */
export interface SavedTopology {
  topology: TopologyMap;
  saved_by: string;
  saved_at: string;
}
/**
 * The Topology Map of a trace, and the file `topology.json`.
 */
export interface TopologyMap {
  schema_version: 1;
  trace: string;
  /**
   * @minItems 1
   */
  nodes: [TopologyNode, ...TopologyNode[]];
}
/**
 * One node with one or more functions.
 */
export interface TopologyNode {
  name: string;
  type: string | [string, string, ...string[]];
  group?: string;
  /**
   * @minItems 1
   */
  addresses: [string | string | string, ...(string | string | string)[]];
}
/**
 * Some traces, the one that came last first.
 */
export interface TracePage {
  items: TraceView[];
  next_cursor: string | null;
}
/**
 * A trace and its people. The first custodian sent the trace first.
 */
export interface TraceView {
  trace_id: string;
  trace_class: TraceClass;
  status: TraceStatus;
  capture_points: string[];
  first_ts: number;
  last_ts: number;
  frame_count: number;
  merged_sha256: string;
  people: TracePersonView[];
}
/**
 * A person on the list of a trace.
 */
export interface TracePersonView {
  subject: string;
  name: string | null;
  role: Role;
  since: string;
}
/**
 * A file in the waiting directory of the Trace Vault.
 */
export interface Upload {
  upload_id: string;
  name: string;
  size: number;
  received: number;
  complete: boolean;
}
/**
 * What the client says about a file before it sends the data.
 */
export interface UploadRequest {
  name: string;
  size: number;
  sha256: string;
}
