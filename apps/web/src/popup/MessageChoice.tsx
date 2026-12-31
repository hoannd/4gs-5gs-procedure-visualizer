import { useQueries, useQuery } from "@tanstack/react-query";
import { Fragment, useEffect, useRef } from "react";

import { usePublication } from "../data/publication";
import type { MessageDetail } from "../schema/message-detail-1.gen";
import { useTranslation } from "../ui/messages";
import { describeEnds } from "./message-ends";
import { makeDetailQuery, makeFirstMessageQuery } from "./message-queries";
import { formatDelay } from "./message-time";

interface EnclosingMessagesProps {
  /** The message of the step, and then each message around it. */
  chain: MessageDetail[];
  openKey: string | null;
  onChoose: (messageKey: string) => void;
}

/** `Attach Request inside Initial UE Message`. Each name opens its message. */
export function EnclosingMessages(props: EnclosingMessagesProps) {
  const { chain, openKey, onChoose } = props;
  const { messages } = useTranslation();
  if (chain.length < 2) {
    return null;
  }
  return (
    <nav className="popup-enclosing" aria-label={messages.enclosingMessages}>
      {chain.map(({ key, summary }, index) => (
        <Fragment key={key}>
          {index > 0 && ` ${messages.insideMessage} `}
          <button
            type="button"
            aria-current={key === openKey || undefined}
            onClick={() => {
              onChoose(key);
            }}
          >
            {summary.msg_name}{" "}
            <span className="protocol muted">{summary.protocol}</span>
          </button>
        </Fragment>
      ))}
    </nav>
  );
}

interface MessageListProps {
  packId: string;
  messageKeys: string[];
  /** The message of the step that is open, or that is inside the open one. */
  boundKey: string | null;
  onChoose: (messageKey: string) => void;
}

/** The messages of a step that has more than one (table E4-8). */
export function MessageList(props: MessageListProps) {
  const { packId, messageKeys, boundKey, onChoose } = props;
  const { source } = usePublication();
  const { messages } = useTranslation();
  const list = useRef<HTMLOListElement>(null);
  const first = useQuery(makeFirstMessageQuery(source, packId));
  const details = useQueries({
    queries: messageKeys.map((key) => makeDetailQuery(source, packId, key)),
  });
  useEffect(() => {
    list.current
      ?.querySelector("[aria-current]")
      ?.scrollIntoView({ block: "nearest" });
  }, [boundKey]);

  const names = new Set(details.map(({ data }) => data?.summary.msg_name));
  names.delete(undefined);
  const describe = (detail: MessageDetail) => [
    ...(first.data
      ? [`+${formatDelay(detail.frame.ts - first.data.frame.ts)} ms`]
      : []),
    ...(names.size > 1 ? [detail.summary.msg_name] : []),
    describeEnds(detail.summary) ?? [],
    `${messages.frame} ${String(detail.frame.number)}`,
  ];
  return (
    <section className="popup-messages">
      <h4>
        {messages.messagesOfStep.replace("{}", String(messageKeys.length))}{" "}
        <span className="muted">{messages.messageKeysHint}</span>
      </h4>
      <ol ref={list}>
        {messageKeys.map((key, index) => {
          const detail = details[index]?.data;
          return (
            <li key={key}>
              <button
                type="button"
                aria-current={key === boundKey || undefined}
                onClick={() => {
                  onChoose(key);
                }}
              >
                {index + 1}.{" "}
                {detail ? describe(detail).flat().join(" · ") : key}
              </button>
            </li>
          );
        })}
      </ol>
    </section>
  );
}
