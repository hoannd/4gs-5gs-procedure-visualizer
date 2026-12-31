import type {
  BindingSetView,
  DetectionLine,
  InstancePage,
  MessageRecord,
  PackLine,
  ProcedureInstance,
  TimelinePage,
} from "../src/schema/api.gen";
import { TRACE_ID } from "./studio-answers";

export const MANIFEST_ID = "mf-0000000000aa";
export const UE_ID = "ue-0000000000bb-1";
export const INSTANCE_ID = "pi-0000000000cc-1";
export const PACK_ID = "ep-0000000000dd-1";
const START = 1_796_117_400_000_000_000;

export function makeInstance(
  changes: Partial<ProcedureInstance> = {},
): ProcedureInstance {
  return {
    instance_id: INSTANCE_ID,
    detection_rev: "dt-0000000000cc",
    ue_id: UE_ID,
    family: "f1",
    signature_id: "g1",
    variant_key: "4g/3a",
    outcome: "success::normal",
    confidence: {
      score: 0.7,
      completeness: 1,
      ending: 1,
      classification: 0,
      linking: 1,
    },
    t_start: START,
    t_end: START + 5_000_000,
    message_keys: [{ message_key: "1532.0", ref: "start" }],
    coverage: { present: ["S11"], absent: [] },
    ciphered_count: 0,
    closed_by: "end",
    origin: "detected",
    ...changes,
  };
}

export function makeRun(changes: Partial<DetectionLine> = {}): DetectionLine {
  return {
    detection_rev: "dt-0000000000cc",
    correlation_rev: "cr-1",
    signature_rev: "rules-2",
    detected_at: "2026-12-31T01:00:00Z",
    is_current: true,
    variants: { "4g/3a": 1 },
    ...changes,
  };
}

export function makeInstancePage(
  changes: Partial<InstancePage> = {},
): InstancePage {
  return {
    trace_id: TRACE_ID,
    detection: {
      schema_version: 1,
      detection_rev: "dt-0000000000cc",
      inputs: {
        correlation_rev: "cr-1",
        signature_rev: "rules-2",
        engine_rev: 1,
        overrides: {},
      },
      quality: {} as InstancePage["detection"]["quality"],
    },
    input_kind: "one_case",
    proposed: INSTANCE_ID,
    items: [
      {
        instance: makeInstance(),
        rank: 1,
        expected_steps: 5,
        partial_messages: 0,
      },
    ],
    next_cursor: null,
    ...changes,
  };
}

function makeMessage(frame: number, msgName: string): MessageRecord {
  return {
    frame,
    sub: 0,
    ts: START + frame * 1_000_000,
    transport: "sctp",
    protocol: "p1",
    msg_type: "t1",
    msg_name: msgName,
    kind: "request",
    cipher_state: "plain",
    decode_quality: "full",
  };
}

export const TIMELINE: TimelinePage = {
  items: [
    {
      message: makeMessage(1532, "First Message"),
      link: null,
      strength: null,
    },
    {
      message: makeMessage(1540, "Last Message"),
      link: null,
      strength: null,
    },
  ],
  next_cursor: null,
};

/** Two steps have a message. The grounds of one of them are weak. */
export function makeBindingSet(
  contentRev: string,
  changes: Partial<BindingSetView> = {},
): BindingSetView {
  const shared = { instance_id: INSTANCE_ID, content_rev: contentRev };
  return {
    binding_set_id: `${INSTANCE_ID}@${contentRev}`,
    trace_id: TRACE_ID,
    manifest_id: MANIFEST_ID,
    instance: makeInstance(),
    content_rev: contentRev,
    review: null,
    bindings: [
      {
        ...shared,
        step_id: "4g/3a/main/s2",
        state: "BOUND",
        message_keys: ["1532.0"],
        method: "typed",
        confidence: 1,
      },
      {
        ...shared,
        step_id: "4g/3a/main/s6",
        state: "BOUND",
        message_keys: ["1540.0"],
        method: "typed_first",
        confidence: 0.5,
      },
      {
        ...shared,
        step_id: "4g/3a/main/s7",
        state: "NO_PACKET",
        message_keys: [],
        method: "none",
        confidence: 0,
        reason: "not_observable:Uu",
      },
    ],
    steps_to_confirm: { "4g/3a/main/s6": "typed_first" },
    roles: { enb: "ENB", mme: "MME" },
    missing_packets: { "4g/3a/main/s7": "not_observable:Uu" },
    nas_contexts: [],
    ...changes,
  };
}

/** A set that waits for the reviewer. The person of the tests is `u1`. */
export function makeSubmittedSet(
  contentRev: string,
  preparedBy = { subject: "u2", name: "minh" },
): BindingSetView {
  return makeBindingSet(contentRev, {
    review: {
      instance_id: INSTANCE_ID,
      content_rev: contentRev,
      state: "submitted",
      prepared_by: preparedBy,
      submitted_at: "2026-12-31T02:00:00Z",
    },
  });
}

export function makePackLine(
  contentRev: string,
  pack: Partial<PackLine["pack"]> = {},
  changes: Partial<PackLine> = {},
): PackLine {
  return {
    pack: {
      pack_id: PACK_ID,
      instance_id: INSTANCE_ID,
      content_rev: contentRev,
      manifest_id: MANIFEST_ID,
      schema_version: 1,
      privacy_profile: "pseudonymized",
      status: "approved",
      prepared_by: "minh",
      approved_by: "lan",
      approved_at: "2026-12-31T03:00:00Z",
      ...pack,
    },
    trace_id: TRACE_ID,
    variant_key: "4g/3a",
    outcome: "success::normal",
    label: null,
    is_default: false,
    ...changes,
  };
}
