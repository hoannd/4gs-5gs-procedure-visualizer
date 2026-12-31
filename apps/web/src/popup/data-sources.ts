import type { DataSource, MessageDetail } from "../schema/message-detail-1.gen";
import { type ByteRange, getByteRange } from "./ie-tree";

/**
 * The bytes of the message in every block (E.4.4). A message can have a body
 * in a second frame, and a block that is joined has parts in the frame.
 */
export function listMessageRanges(detail: MessageDetail): ByteRange[] {
  const own = [
    detail.pdu,
    ...detail.tree
      .filter((node) => node.kind === "proto")
      .flatMap((node) => getByteRange(node) ?? [])
      .filter((range) => range.source !== detail.pdu.source),
  ];
  const parts = detail.sources.flatMap((source) =>
    (source.fragments ?? []).flatMap(({ offset, length, place }) => {
      if (!place) {
        return [];
      }
      const inBlock = own.filter((range) => range.source === source.id);
      // The message can be in a block that was made from this one.
      const ranges = inBlock.length > 0 ? inBlock : [{ offset, length }];
      return ranges.flatMap((range) => {
        const start = Math.max(range.offset, offset);
        const end = Math.min(range.offset + range.length, offset + length);
        return end > start
          ? {
              source: place.source,
              offset: place.offset + start - offset,
              length: end - start,
            }
          : [];
      });
    }),
  );
  return [...own, ...parts];
}

/** A block that PSIM changed, and the same frame before the change. */
export interface ComparedSources {
  changed: DataSource;
  original: DataSource;
}

/** The pair that a block belongs to, or `null` for any other block. */
export function findComparedSources(
  sources: DataSource[],
  id: number,
): ComparedSources | null {
  let changed: DataSource | null = null;
  for (const source of sources) {
    if (source.kind === "deciphered") {
      changed = source;
    } else if (source.kind === "original" && changed) {
      if (id === source.id || id === changed.id) {
        return { changed, original: source };
      }
    }
  }
  return null;
}

/** The offsets at which two blocks of the same length are different. */
export function listDifferences(
  first: Uint8Array,
  second: Uint8Array,
): ReadonlySet<number> {
  const found = new Set<number>();
  first.forEach((byte, offset) => {
    if (byte !== second[offset]) {
      found.add(offset);
    }
  });
  return found;
}

/** The frames that carried a joined block, each one once. */
export function listFragmentFrames(source: DataSource): number[] {
  return [...new Set((source.fragments ?? []).map((part) => part.frame))];
}

/** The other frames with a part of a block that has a part in this one. */
export function listOtherFrames(sources: DataSource[], id: number): number[] {
  const frames = sources.flatMap((source) => {
    const own = (source.fragments ?? []).find(
      (part) => part.place?.source === id,
    );
    return own
      ? listFragmentFrames(source).filter((frame) => frame !== own.frame)
      : [];
  });
  return [...new Set(frames)];
}
