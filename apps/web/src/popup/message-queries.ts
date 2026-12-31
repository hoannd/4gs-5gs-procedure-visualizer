import { queryOptions } from "@tanstack/react-query";

import { readAnnotations, readFirstMessage } from "../data/message-files";
import type { ViewerDataSource } from "../data/viewer-data-source";
import type { MessageDetail } from "../schema/message-detail-1.gen";

// The popup and the preload use the same keys, so a file is read once. The
// files of a pack and of a content version never change (E.1.3).

export function makeDetailQuery(
  source: ViewerDataSource,
  packId: string,
  messageKey: string,
) {
  return queryOptions({
    queryKey: ["message-detail", packId, messageKey],
    queryFn: () => source.readMessageDetail(packId, messageKey),
    staleTime: Infinity,
  });
}

export function makeSpecEntryQuery(
  source: ViewerDataSource,
  contentRev: string,
  specKey: string,
) {
  return queryOptions({
    queryKey: ["spec-entry", contentRev, specKey],
    queryFn: () => source.readSpecEntry(contentRev, specKey),
    staleTime: Infinity,
  });
}

/** The first message of the pack. The popup shows times from here. */
export function makeFirstMessageQuery(
  source: ViewerDataSource,
  packId: string,
) {
  return queryOptions({
    queryKey: ["first-message", packId],
    queryFn: () => readFirstMessage(source, packId),
    staleTime: Infinity,
  });
}

/** `pack.json`, or `null` for bindings that are not a pack yet. */
export function makePackQuery(source: ViewerDataSource, packId: string) {
  return queryOptions({
    queryKey: ["pack-file", packId],
    queryFn: () => source.readPack(packId),
    staleTime: Infinity,
  });
}

export function makeAnnotationsQuery(source: ViewerDataSource, packId: string) {
  return queryOptions({
    queryKey: ["annotations", packId],
    queryFn: () => readAnnotations(source, packId),
    staleTime: Infinity,
  });
}

/** The main message of the step before this one that has a message. */
export function makePreviousMessageQuery(
  source: ViewerDataSource,
  packId: string,
  step: string,
) {
  return queryOptions({
    queryKey: ["previous-message", packId, step],
    queryFn: async () => {
      const { bindings } = await source.readBindings(packId);
      const index = bindings.findIndex((item) => item.step === step);
      const before = bindings
        .slice(0, Math.max(index, 0))
        .findLast((item) => item.message_keys.length > 0);
      const [key] = before?.message_keys ?? [];
      return key === undefined ? null : source.readMessageDetail(packId, key);
    },
    staleTime: Infinity,
  });
}

/** A message, and then each message around it, from the inside out. */
export function makeEnclosingQuery(
  source: ViewerDataSource,
  packId: string,
  messageKey: string,
) {
  return queryOptions({
    queryKey: ["enclosing-messages", packId, messageKey],
    queryFn: () => readChain(source, packId, messageKey),
    staleTime: Infinity,
  });
}

/** The first of some messages that is inside `outerKey`, or `null`. */
export function makeEnclosedQuery(
  source: ViewerDataSource,
  packId: string,
  messageKeys: readonly string[],
  outerKey: string,
) {
  return queryOptions({
    queryKey: ["enclosed-message", packId, messageKeys, outerKey],
    queryFn: async () => {
      for (const messageKey of messageKeys) {
        const chain = await readChain(source, packId, messageKey);
        if (chain.some((item) => item.key === outerKey)) {
          return messageKey;
        }
      }
      return null;
    },
    staleTime: Infinity,
  });
}

async function readChain(
  source: ViewerDataSource,
  packId: string,
  messageKey: string,
): Promise<MessageDetail[]> {
  const chain: MessageDetail[] = [];
  let next: string | null | undefined = messageKey;
  // A key that comes back would never end.
  while (next && !chain.some((item) => item.key === next)) {
    const detail = await source.readMessageDetail(packId, next);
    chain.push(detail);
    next = detail.parent;
  }
  return chain;
}
