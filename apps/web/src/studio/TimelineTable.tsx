import type { ReactNode } from "react";

import type { LinkedMessageView, MessageRecord } from "../schema/api.gen";
import { useFormats } from "./format";
import { useReviewMessages } from "./review-messages";
import { useStudioMessages } from "./studio-messages";

export function getMessageKey({ frame, sub }: MessageRecord): string {
  return `${String(frame)}.${String(sub)}`;
}

interface TimelineTableProps {
  titleId: string;
  items: readonly LinkedMessageView[];
  /** The messages that a signature matched. */
  matched?: ReadonlySet<string>;
  /** What a person can do with a message. */
  renderActions?: (message: MessageRecord) => ReactNode;
}

/** The messages of one UE by time, and why each one belongs to it. */
export function TimelineTable(props: TimelineTableProps) {
  const { titleId, items, matched, renderActions } = props;
  const messages = useReviewMessages();
  const { frames } = useStudioMessages();
  const formats = useFormats();
  if (items.length === 0) {
    return <p>{messages.noMessages}</p>;
  }
  return (
    <div className="table-box timeline">
      <table aria-labelledby={titleId}>
        <thead>
          <tr>
            {matched && <th>{messages.matched}</th>}
            <th className="number">{frames}</th>
            <th>{messages.time}</th>
            <th>{messages.interface}</th>
            <th>{messages.from}</th>
            <th>{messages.to}</th>
            <th>{messages.message}</th>
            <th>{messages.cause}</th>
            <th>{messages.readable}</th>
            <th>{messages.whyThisUE}</th>
            {renderActions && <th />}
          </tr>
        </thead>
        <tbody>
          {items.map(({ message, link, strength }) => {
            const key = getMessageKey(message);
            const isMatched = matched?.has(key) ?? false;
            return (
              <tr key={key} data-matched={isMatched || undefined}>
                {matched && <td>{isMatched && "✓"}</td>}
                <td className="number">{key}</td>
                <td>{formats.clock(message.ts)}</td>
                <td>{message.interface}</td>
                <td>{message.src_node ?? message.src_ip}</td>
                <td>{message.dst_node ?? message.dst_ip}</td>
                <td>{message.msg_name ?? message.msg_type}</td>
                <td>{message.cause}</td>
                <td data-cipher={message.cipher_state}>
                  {messages[`cipher${message.cipher_state}`]}
                </td>
                <td>
                  {link !== null && messages[`link${link}`]}
                  {strength === "weak" && ` (${messages.strengthweak})`}
                </td>
                {renderActions && <td>{renderActions(message)}</td>}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
