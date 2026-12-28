import type {
  BuiltLifeline,
  BuiltScreen,
  MessageStep,
} from "../src/schema/built-content-1.gen";

type Step = BuiltScreen["steps"][number];

// The clauses are not checked against the spec, so there is no number here.
const SPEC = { doc: "TS 23.401", clause: "not checked" };

function lifeline(
  key: string,
  label: string,
  type: string,
  group: string,
): BuiltLifeline {
  return {
    key,
    label,
    type,
    group,
    group_label: { vi: group },
    collapsed: false,
  };
}

function message(
  id: string,
  from: string,
  to: string,
  link: string,
  label: string,
  changes: Partial<MessageStep> = {},
): Step {
  return {
    id,
    kind: "message",
    from,
    to,
    interface: link,
    label: { vi: label },
    spec_ref: SPEC,
    ...changes,
  };
}

function action(id: string, at: string, label: string): Step {
  return { id, kind: "action", at, label: { vi: label } };
}

function tunnel(id: string, between: [string, string], label: string): Step {
  return {
    id,
    kind: "tunnel",
    between,
    name: "s1_bearer",
    event: "modified",
    label: { vi: label },
  };
}

const NOT_SEEN = { observable: false };
const OPTIONAL = { optional: true };

/**
 * The S1 handover 4g/6a as one long screen: tables D3-15, D3-16 and D3-17 of
 * SAD-PSIM-001 one after the other, with new numbers. It is only for tests.
 * The real content of 6a has three screens and is not written yet.
 */
export const HANDOVER_SCREEN: BuiltScreen = {
  key: "main",
  title: { vi: "S1 handover" },
  lifelines: [
    lifeline("ue", "UE", "ue", "E-UTRAN"),
    lifeline("source_enb", "Source eNB", "enb", "E-UTRAN"),
    lifeline("target_enb", "Target eNB", "enb", "E-UTRAN"),
    lifeline("mme", "MME", "mme", "EPC"),
    lifeline("sgw", "S-GW", "sgw", "EPC"),
  ],
  phases: [
    { key: "preparation", title: { vi: "Preparation" }, from: "s1", to: "s8" },
    { key: "execution", title: { vi: "Execution" }, from: "s9", to: "s15" },
    { key: "completion", title: { vi: "Completion" }, from: "s16", to: "s24" },
  ],
  steps: [
    message("s1", "ue", "source_enb", "Uu", "Measurement Report", NOT_SEEN),
    action(
      "s2",
      "source_enb",
      "Quyết định handover qua S1, vì không có X2 tới đích",
    ),
    message("s3", "source_enb", "mme", "S1-MME", "Handover Required"),
    message("s4", "mme", "target_enb", "S1-MME", "Handover Request"),
    action("s5", "target_enb", "Cấp tài nguyên vô tuyến"),
    message(
      "s6",
      "target_enb",
      "mme",
      "S1-MME",
      "Handover Request Acknowledge",
    ),
    message(
      "s7",
      "mme",
      "sgw",
      "S11",
      "Create Indirect Data Forwarding Tunnel Request",
      OPTIONAL,
    ),
    message(
      "s8",
      "sgw",
      "mme",
      "S11",
      "Create Indirect Data Forwarding Tunnel Response",
      OPTIONAL,
    ),
    message("s9", "mme", "source_enb", "S1-MME", "Handover Command"),
    message(
      "s10",
      "source_enb",
      "ue",
      "Uu",
      "RRC Connection Reconfiguration, lệnh handover",
      NOT_SEEN,
    ),
    message("s11", "source_enb", "mme", "S1-MME", "eNB Status Transfer"),
    message("s12", "mme", "target_enb", "S1-MME", "MME Status Transfer"),
    tunnel(
      "s13",
      ["source_enb", "target_enb"],
      "Dữ liệu downlink được chuyển tiếp qua S-GW",
    ),
    action("s14", "ue", "Rời cell nguồn, đồng bộ với cell đích"),
    message(
      "s15",
      "ue",
      "target_enb",
      "Uu",
      "RRC Connection Reconfiguration Complete",
      NOT_SEEN,
    ),
    message("s16", "target_enb", "mme", "S1-MME", "Handover Notify"),
    message("s17", "mme", "sgw", "S11", "Modify Bearer Request"),
    message("s18", "sgw", "mme", "S11", "Modify Bearer Response"),
    tunnel("s19", ["target_enb", "sgw"], "S1 bearer đi tới eNB đích"),
    message("s20", "sgw", "source_enb", "S1-U", "End Marker"),
    message("s21", "mme", "source_enb", "S1-MME", "UE Context Release Command"),
    message(
      "s22",
      "source_enb",
      "mme",
      "S1-MME",
      "UE Context Release Complete",
    ),
    message(
      "s23",
      "mme",
      "sgw",
      "S11",
      "Delete Indirect Data Forwarding Tunnel Request",
      OPTIONAL,
    ),
    message(
      "s24",
      "sgw",
      "mme",
      "S11",
      "Delete Indirect Data Forwarding Tunnel Response",
      OPTIONAL,
    ),
  ],
};
