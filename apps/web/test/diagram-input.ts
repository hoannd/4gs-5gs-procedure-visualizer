import type { Band, DiagramInput } from "../src/render/diagram";
import { estimateTextWidth } from "../src/render/text";
import type {
  BuiltScreen,
  DisplayedState,
} from "../src/schema/built-content-1.gen";

/** An input with the fixed table of widths, the same on each machine. */
export function makeDiagramInput(
  screen: BuiltScreen,
  changes: Partial<DiagramInput> = {},
): DiagramInput {
  return {
    screen,
    hiddenLifelines: new Set(),
    collapsedGroups: new Set(),
    collapsedPhases: new Set(),
    bands: null,
    roles: {},
    texts: {
      pickText: (text) => text.vi,
      optional: "tuỳ chọn",
      describeHiddenNode: (label) => `${label} đang ẩn`,
      describeHiddenSteps: (count) => `${String(count)} bước đang ẩn`,
      describePhaseSteps: (count) => `${String(count)} bước`,
      timerEvents: { start: "bắt đầu", stop: "dừng", expire: "hết hạn" },
      tunnelEvents: {
        established: "đã thiết lập",
        modified: "đã sửa đổi",
        released: "đã giải phóng",
        buffering: "đang giữ dữ liệu",
      },
    },
    measureText: estimateTextWidth,
    ...changes,
  };
}

const CONNECTED: DisplayedState = {
  label: { vi: "Connected" },
  color: "state-connected",
  shape: "solid_wave",
  when: {},
};

function makeBand(title: string, bearerEnd: string): Band {
  return {
    title,
    displayed: CONNECTED,
    values: "EMM-REGISTERED, ECM-CONNECTED, RRC-CONNECTED",
    tunnels: [
      {
        name: "s1_bearer",
        label: "S1 bearer: đã thiết lập",
        state: "established",
        between: [bearerEnd, "sgw"],
      },
      {
        name: "s5_bearer",
        label: "S5 bearer: đã thiết lập",
        state: "established",
        between: null,
      },
    ],
  };
}

/** The bands of the handover: its bearer goes to the other station. */
export const HANDOVER_BANDS = {
  enter: makeBand("Trước procedure", "source_enb"),
  leave: makeBand("Sau procedure", "target_enb"),
};
