import type { DiagramInput } from "../src/render/diagram";
import { estimateTextWidth } from "../src/render/text";
import type { BuiltScreen } from "../src/schema/built-content-1.gen";

/** An input with the fixed table of widths, the same on each machine. */
export function makeDiagramInput(
  screen: BuiltScreen,
  changes: Partial<DiagramInput> = {},
): DiagramInput {
  return {
    screen,
    hiddenLifelines: new Set(),
    roles: {},
    texts: {
      pickText: (text) => text.vi,
      optional: "tuỳ chọn",
      describeHiddenNode: (label) => `${label} đang ẩn`,
      describeHiddenSteps: (count) => `${String(count)} bước đang ẩn`,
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
