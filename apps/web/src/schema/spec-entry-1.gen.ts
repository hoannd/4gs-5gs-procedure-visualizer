// Made from schemas/spec-entry-1.json by `npm run schema`. Do not edit.

/**
 * Structure of one type of message. It has no text of the spec.
 */
export interface SpecEntry {
  schema_version: 1;
  spec_key: string;
  protocol: string;
  name: string;
  release: string;
  direction?: string | null;
  source: SpecSource;
  ies: SpecIE[];
  generated: SpecGeneration;
}
/**
 * Document from which the entry comes.
 */
export interface SpecSource {
  doc: string;
  version: string;
  clause?: string | null;
  kind: "ie_table" | "asn1" | "openapi" | "manual";
  file?: string | null;
}
/**
 * One IE. `presence` is mandatory, optional or conditional.
 */
export interface SpecIE {
  id: string;
  name: string;
  presence: "M" | "O" | "C";
  type?: string | null;
  ref?: string | null;
  condition?: string | null;
  attrs?: SpecIEAttributes;
  field_hints?: string[];
  children?: SpecIE[];
}
/**
 * Properties that only some protocols have (table Z2-3).
 */
export interface SpecIEAttributes {
  iei?: string;
  format?: string;
  length?: string;
  ie_id?: number;
  criticality?: "reject" | "ignore" | "notify";
  json_type?: string;
  instance?: number;
  ie_type?: number;
  [k: string]: unknown;
}
/**
 * Who made the entry, and whether a person compared it.
 */
export interface SpecGeneration {
  tool_rev: string;
  at: string;
  reviewed: boolean;
}
