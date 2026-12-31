import { useQuery } from "@tanstack/react-query";
import { type ReactNode, useState } from "react";

import { usePublication } from "../data/publication";
import type { PackBinding } from "../schema/evidence-pack-1.gen";
import type { MessageDetail } from "../schema/message-detail-1.gen";
import { useTranslation } from "../ui/messages";
import { FileProblem } from "./FileProblem";
import {
  makeFirstMessageQuery,
  makePackQuery,
  makePreviousMessageQuery,
} from "./message-queries";
import { formatDelay, formatTime } from "./message-time";
import { hasRealData } from "./use-copying";

interface FrameFactsProps {
  packId: string;
  binding: PackBinding;
  detail: MessageDetail;
}

/** Where the message comes from, and who approved it (table E4-9). */
export function FrameFacts(props: FrameFactsProps) {
  const { messages } = useTranslation();
  const [isOpen, setOpen] = useState(false);
  return (
    <details
      className="popup-frame"
      open={isOpen}
      onToggle={(event) => {
        setOpen(event.currentTarget.open);
      }}
    >
      <summary>{messages.frameFacts}</summary>
      {isOpen && <Facts {...props} />}
    </details>
  );
}

function Facts({ packId, binding, detail }: FrameFactsProps) {
  const { source } = usePublication();
  const { messages } = useTranslation();
  const first = useQuery(makeFirstMessageQuery(source, packId));
  const previous = useQuery(
    makePreviousMessageQuery(source, packId, binding.step),
  );
  const pack = useQuery(makePackQuery(source, packId));
  const { frame, summary, pdu } = detail;
  const describeDelay = (from: MessageDetail, words: string) => {
    const delay = formatDelay(frame.ts - from.frame.ts);
    return `${delay.startsWith("-") ? "" : "+"}${delay} ms ${words}`;
  };
  return (
    <dl className="popup-facts">
      <Fact name={messages.messageKey}>{detail.key}</Fact>
      <Fact name={messages.timeUTC}>
        {formatTime(frame.ts)}
        {!hasRealData(detail) && (
          <span className="muted"> ({messages.timeMayBeMoved})</span>
        )}
        {first.data && (
          <div>{describeDelay(first.data, messages.sinceStart)}</div>
        )}
        {previous.data && (
          <div>{describeDelay(previous.data, messages.sincePrevious)}</div>
        )}
      </Fact>
      <Fact name={messages.sizeOfFrame}>
        {messages.frameSize
          .replace("{}", String(frame.len))
          .replace("{}", String(pdu.length))}
        {frame.cap_len < frame.len && (
          <div className="notice">
            {messages.frameCut.replace("{}", String(frame.cap_len))}
          </div>
        )}
      </Fact>
      {frame.capture_point && (
        <Fact name={messages.capturePoint}>{frame.capture_point}</Fact>
      )}
      {summary.src && summary.dst && (
        <Fact name={messages.addresses}>
          {summary.src} → {summary.dst}
        </Fact>
      )}
      <Fact name={messages.decoding}>
        {[
          ...(pack.data?.wireshark ? [`Wireshark ${pack.data.wireshark}`] : []),
          messages[`cipher${detail.cipher_state}`],
          messages[`decode${detail.decode_quality}`],
        ].join(", ")}
        {pack.data && (
          <div>
            <code>{pack.data.manifest_id}</code>
          </div>
        )}
      </Fact>
      <Fact name={messages.packFacts}>
        {pack.data ? (
          <>
            <code>{pack.data.pack_id}</code>, {pack.data.content_rev}
            <div>
              {messages.approvedBy
                .replace("{}", () => pack.data?.approved_by ?? "")
                .replace("{}", pack.data.approved_at.slice(0, 10))}
            </div>
          </>
        ) : pack.data === null ? (
          messages.notReviewedYet
        ) : (
          <FileProblem error={pack.error} />
        )}
      </Fact>
    </dl>
  );
}

function Fact({ name, children }: { name: string; children: ReactNode }) {
  return (
    <>
      <dt>{name}</dt>
      <dd>{children}</dd>
    </>
  );
}
