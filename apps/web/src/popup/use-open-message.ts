import { useQuery } from "@tanstack/react-query";
import { useEffect, useEffectEvent, useRef } from "react";
import { useSearchParams } from "react-router";

import { usePublication } from "../data/publication";
import type { MessageDetail } from "../schema/message-detail-1.gen";
import { makeEnclosedQuery, makeEnclosingQuery } from "./message-queries";
import { setMessage } from "./popup-link";

export interface OpenMessage {
  /** The message in the three tabs. `null` when the step has none. */
  openKey: string | null;
  /** The message of the step: the open one, or the one inside it. */
  boundKey: string | null;
  /** That message, and then each message around it, from the inside out. */
  chain: MessageDetail[];
  choose: (messageKey: string) => void;
}

/**
 * The message that the popup shows. A step can have several, and a message
 * can be inside another one (SAD-PSIM-001, E.4.7).
 */
export function useOpenMessage(
  packId: string | null,
  messageKeys: readonly string[],
): OpenMessage {
  const { source } = usePublication();
  const [searchParams, setSearchParams] = useSearchParams();
  const wantedKey = searchParams.get("msg");
  const mainKey = messageKeys[0] ?? null;
  const isBound = wantedKey === null || messageKeys.includes(wantedKey);

  const enclosed = useQuery({
    ...makeEnclosedQuery(source, packId ?? "", messageKeys, wantedKey ?? ""),
    enabled: packId !== null && !isBound,
  });
  // A link can name a message that is not a part of this step.
  const isOuter = !isBound && Boolean(enclosed.data);
  const boundKey = isBound
    ? (wantedKey ?? mainKey)
    : (enclosed.data ?? mainKey);
  const openKey = isOuter ? wantedKey : boundKey;

  const chain = useQuery({
    ...makeEnclosingQuery(source, packId ?? "", boundKey ?? ""),
    enabled: packId !== null && boundKey !== null,
  });

  const choose = (messageKey: string) => {
    setSearchParams(
      (current) =>
        setMessage(current, messageKey === mainKey ? null : messageKey),
      // The button "back" leaves the popup, not the message (E.1.2).
      { replace: true, preventScrollReset: true },
    );
  };

  // The message that a key asked for, until the page shows it. A person who
  // presses the key fast does not lose a message.
  const askedKey = useRef<string | null>(null);
  useEffect(() => {
    askedKey.current = null;
  }, [openKey, messageKeys]);
  const handleKey = useEffectEvent((event: KeyboardEvent) => {
    const distance = KEY_DISTANCES[event.key];
    if (
      distance === undefined ||
      event.defaultPrevented ||
      hasOtherUse(event)
    ) {
      return;
    }
    const index = messageKeys.indexOf(askedKey.current ?? boundKey ?? "");
    const next = messageKeys[index + distance];
    if (index !== -1 && next !== undefined) {
      event.preventDefault();
      askedKey.current = next;
      choose(next);
    }
  });
  const hasSeveral = messageKeys.length > 1;
  useEffect(() => {
    if (!hasSeveral) {
      return undefined;
    }
    // The focus can be on the diagram or in the popup.
    const listener = (event: KeyboardEvent) => {
      handleKey(event);
    };
    document.addEventListener("keydown", listener);
    return () => {
      document.removeEventListener("keydown", listener);
    };
  }, [hasSeveral]);

  return { openKey, boundKey, chain: chain.data ?? [], choose };
}

const KEY_DISTANCES: Readonly<Record<string, number>> = { "[": -1, "]": 1 };

function hasOtherUse(event: KeyboardEvent): boolean {
  // Some keyboards need AltGr for a bracket. It counts as Ctrl and Alt.
  const isShortcut =
    event.metaKey ||
    ((event.ctrlKey || event.altKey) && !event.getModifierState("AltGraph"));
  return (
    isShortcut ||
    (event.target instanceof Element &&
      event.target.matches("input, select, textarea"))
  );
}
