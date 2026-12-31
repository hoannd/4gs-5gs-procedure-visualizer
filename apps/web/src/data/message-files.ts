import type { PackAnnotation } from "../schema/evidence-pack-1.gen";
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

const ANNOTATIONS_FILE = "annotations.json";

/** The notes of the pack. `pack.json` tells whether there is such a file. */
export async function readAnnotations(
  source: ViewerDataSource,
  packId: string,
): Promise<PackAnnotation[]> {
  const pack = await source.readPack(packId);
  if (!pack?.files.some((file) => file.path === ANNOTATIONS_FILE)) {
    return [];
  }
  return (await source.readAnnotations(packId)).annotations;
}
