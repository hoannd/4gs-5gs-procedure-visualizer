import type {
  BuiltLifeline,
  BuiltScreen,
} from "../src/schema/built-content-1.gen";

const SPEC = { doc: "TS 00.000", clause: "example" };

function lifeline(key: string, group: string): BuiltLifeline {
  return {
    key,
    label: key.toUpperCase(),
    type: key,
    group,
    group_label: { vi: `Group ${group}` },
    collapsed: false,
  };
}

/** One step of each kind and of each event. No real procedure is like this. */
export const STEP_KINDS_SCREEN: BuiltScreen = {
  key: "main",
  title: { vi: "Step kinds" },
  lifelines: [
    lifeline("a", "one"),
    lifeline("b", "one"),
    lifeline("c", "two"),
    lifeline("d", "three"),
  ],
  phases: [],
  steps: [
    {
      id: "s1",
      kind: "message",
      from: "a",
      to: "c",
      interface: "If1",
      label: { vi: "Message with a node between" },
      match: { msg_type: "x.Message", via: ["b"] },
      spec_ref: SPEC,
    },
    {
      id: "s2",
      kind: "action",
      at: "d",
      label: { vi: "Hộp ở cột cuối với một dòng chữ dài" },
    },
    {
      id: "s3",
      kind: "note",
      over: ["b", "c"],
      label: { vi: "Note" },
      text: { vi: "Một ghi chú phủ hai lifeline và không có link riêng" },
    },
    {
      id: "s4",
      kind: "timer",
      at: "a",
      label: { vi: "Timer" },
      timer: "T1",
      event: "start",
    },
    {
      id: "s5",
      kind: "timer",
      at: "a",
      label: { vi: "Timer" },
      timer: "T1",
      event: "stop",
    },
    {
      id: "s6",
      kind: "timer",
      at: "d",
      label: { vi: "Timer" },
      timer: "Implicit detach timer",
      event: "expire",
    },
    {
      id: "s7",
      kind: "state",
      at: "a",
      label: { vi: "Idle" },
      set: { ecm: "ECM-IDLE", rrc: "RRC-IDLE" },
    },
    ...(["established", "modified", "released", "buffering"] as const).map(
      (event, index) => ({
        id: `s${String(8 + index)}`,
        kind: "tunnel" as const,
        between: ["b", "d"] as [string, string],
        name: "bearer",
        event,
        label: { vi: "Bearer" },
      }),
    ),
    {
      id: "s12",
      kind: "message",
      from: "c",
      to: "b",
      interface: "If2",
      label: { vi: "Namf_Communication_N1N2MessageTransfer Request" },
      optional: true,
      spec_ref: SPEC,
    },
  ],
};
