import type { MessageSummary } from "../schema/message-detail-1.gen";

/** The nodes of the trace at both ends, or their addresses. */
export function describeEnds(summary: MessageSummary): string | null {
  const from = summary.src_node ?? summary.src;
  const to = summary.dst_node ?? summary.dst;
  return from && to ? `${from} → ${to}` : null;
}
