import type { DataSource, MessageDetail } from "../schema/message-detail-1.gen";
import { useTranslation } from "../ui/messages";
import { listFragmentFrames, listOtherFrames } from "./data-sources";

/** Says what a block is when its bytes are not those of the trace (E.4.4). */
export function SourceNote({
  detail,
  source,
}: {
  detail: MessageDetail;
  source: DataSource;
}) {
  const { messages } = useTranslation();
  const lines: string[] = [];
  const frames = listFragmentFrames(source);
  if (frames.length > 0) {
    lines.push(messages.sourceJoined.replace("{}", frames.join(", ")));
  } else if (source.kind === "reassembled") {
    lines.push(messages.sourceReassembled);
  }
  if (source.kind === "decrypted") {
    lines.push(messages.sourceDecrypted);
  } else if (source.kind === "deciphered") {
    lines.push(messages.sourceDeciphered);
  } else if (source.kind === "original") {
    lines.push(messages.sourceOriginal);
  } else if (source.kind === undefined) {
    lines.push(messages.sourceDerived);
  } else if (source.kind === "frame" && source.id !== 0) {
    lines.push(messages.sourceSecondFrame);
  }
  const others = listOtherFrames(detail.sources, source.id);
  if (others.length > 0) {
    lines.push(messages.otherParts.replace("{}", others.join(", ")));
  }
  const second = detail.sources.filter(
    (item) => item.kind === "frame" && item.id !== 0,
  );
  if (source.id === 0 && second.length > 0) {
    const names = second.map((item) => item.name).join(", ");
    lines.push(messages.restInBlock.replace("{}", names));
  }
  if (lines.length === 0) {
    return null;
  }
  return (
    <p className="source-note">
      {lines.join(" ")}
      {source.note && (
        <>
          {" "}
          <span lang="en">({source.note})</span>
        </>
      )}
    </p>
  );
}
