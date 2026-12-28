import type { MessageDetail } from "../schema/message-detail-1.gen";
import type { ViewerDataSource } from "./viewer-data-source";

/** `355.0` is message 0 of frame 355, and S1 numbers the frames by time. */
function getFrameNumber(messageKey: string): number {
  return Number.parseInt(messageKey, 10);
}

/** The first message of the pack. The popup shows times from here. */
export async function readFirstMessage(
  source: ViewerDataSource,
  packId: string,
): Promise<MessageDetail | null> {
  const { bindings } = await source.readBindings(packId);
  const [first] = bindings
    .flatMap((item) => item.message_keys)
    .sort((one, other) => getFrameNumber(one) - getFrameNumber(other));
  return first === undefined ? null : source.readMessageDetail(packId, first);
}
