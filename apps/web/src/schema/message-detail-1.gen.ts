// Made from schemas/message-detail-1.json by `npm run schema`. Do not edit.

/**
 * Whether the payload of a message can be read.
 */
export type CipherState = "plain" | "deciphered" | "ciphered";
/**
 * Whether the dissector read the whole PDU (B.5.3).
 */
export type DecodeQuality = "full" | "partial";
/**
 * Origin of a block of bytes in the tab Hex.
 */
export type DataSourceKind =
  "frame" | "reassembled" | "decrypted" | "deciphered" | "original";
/**
 * Kind of a node in the tree of IEs (table Z2-2).
 */
export type NodeKind = "proto" | "field" | "generated" | "expert";
/**
 * Whether the dissector understood a node.
 */
export type NodeQuality = "ok" | "malformed" | "unknown" | "ciphered";
/**
 * Format of a body that people read as text.
 */
export type TextFormat = "json";
/**
 * How an Evidence Pack shows subscriber data (table C9-3).
 */
export type PrivacyProfile = "raw" | "pseudonymized";

/**
 * The file `messages/<frame>.<sub>.json`.
 */
export interface MessageDetail {
  schema_version: 1;
  key: string;
  parent?: string | null;
  frame: FrameInfo;
  summary: MessageSummary;
  cipher_state: CipherState;
  cipher_note?: string | null;
  decode_quality: DecodeQuality;
  flags?: string[];
  /**
   * @minItems 1
   */
  sources: [DataSource, ...DataSource[]];
  pdu: PDURange;
  carrier?: DetailNode[];
  tree: DetailNode[];
  /**
   * @minItems 1
   */
  bodies?: [TextBody, ...TextBody[]];
  privacy?: PrivacyMark;
}
/**
 * Facts about the frame that carried the message.
 */
export interface FrameInfo {
  number: number;
  ts: number;
  len: number;
  cap_len: number;
  capture_point?: string | null;
}
/**
 * Head line of the popup.
 */
export interface MessageSummary {
  protocol: string;
  msg_type: string;
  msg_name: string;
  interface?: string | null;
  src_node?: string | null;
  dst_node?: string | null;
  src?: string | null;
  dst?: string | null;
}
/**
 * One block of bytes.
 */
export interface DataSource {
  id: number;
  name: string;
  kind?: DataSourceKind;
  length: number;
  bytes: string;
  /**
   * @minItems 1
   */
  fragments?: [SourceFragment, ...SourceFragment[]];
  note?: string;
}
/**
 * A part of a joined data source, and the frame that carried it.
 */
export interface SourceFragment {
  frame: number;
  offset: number;
  length: number;
  place?: FragmentPlace;
}
/**
 * Where the bytes of a fragment are in another data source.
 */
export interface FragmentPlace {
  source: number;
  offset: number;
}
/**
 * Place of the PDU in a data source.
 */
export interface PDURange {
  source: number;
  offset: number;
  length: number;
}
/**
 * One node in the tree of IEs.
 */
export interface DetailNode {
  label: string;
  field?: string | null;
  kind?: NodeKind;
  source?: number;
  offset?: number;
  length?: number;
  quality?: NodeQuality;
  spec_ie?: string | null;
  masked?: boolean;
  children?: DetailNode[];
}
/**
 * Place of a body that people read as text.
 */
export interface TextBody {
  source: number;
  offset: number;
  length: number;
  format: TextFormat;
}
/**
 * Privacy profile of the file and the bytes that it changed.
 */
export interface PrivacyMark {
  profile: PrivacyProfile;
  masked?: MaskedRange[];
}
/**
 * Bytes that the privacy filter replaced.
 */
export interface MaskedRange {
  source: number;
  offset: number;
  length: number;
  [k: string]: unknown;
}
