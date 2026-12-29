import { queryOptions } from "@tanstack/react-query";

import type { ViewerDataSource } from "../data/viewer-data-source";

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
