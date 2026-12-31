import { useVirtualizer } from "@tanstack/react-virtual";
import { type KeyboardEvent, useEffect, useMemo, useRef } from "react";

import type { MessageDetail } from "../schema/message-detail-1.gen";
import { useTranslation } from "../ui/messages";
import { decodeBytes } from "./hex-bytes";
import type { HexMarks } from "./HexRow";
import {
  type ByteRange,
  findItemAtByte,
  type IETree,
  type TreeItem,
} from "./ie-tree";
import { layOutJson, type TextPart } from "./json-text";

const ROW_HEIGHT = 22;

interface JsonTextProps {
  detail: MessageDetail;
  tree: IETree;
  marks: HexMarks;
  selected: TreeItem | null;
  onSelect: (item: TreeItem) => void;
}

interface Place {
  row: number;
  source: number;
  part: TextPart;
}

/** The JSON body as text. It shares the chosen node with the tree (E.4.2). */
export function JsonText(props: JsonTextProps) {
  const { detail, tree, marks, onSelect } = props;
  const { messages } = useTranslation();
  const lines = useMemo(
    () =>
      (detail.bodies ?? []).flatMap(({ source, offset, length }) => {
        const block = detail.sources.find((item) => item.id === source);
        const bytes = decodeBytes(block?.bytes ?? "");
        return layOutJson(bytes, offset, length).map((line) => ({
          ...line,
          source,
        }));
      }),
    [detail],
  );
  // The keys move from one name or value to the next one.
  const words = useMemo(
    () =>
      lines.flatMap(({ source, parts }, row): Place[] =>
        parts
          .filter((part) => part.isWord)
          .map((part) => ({ row, source, part })),
      ),
    [lines],
  );
  const isIn = (range: ByteRange, source: number, part: TextPart) =>
    range.source === source &&
    part.start < range.offset + range.length &&
    range.offset < part.end;
  const { selected } = marks;
  const activeIndex = selected
    ? words.findIndex(({ source, part }) => isIn(selected, source, part))
    : -1;
  const activeRow = words[activeIndex]?.row;

  const frame = useRef<HTMLDivElement>(null);
  const virtualizer = useVirtualizer({
    count: lines.length,
    getScrollElement: () => frame.current,
    estimateSize: () => ROW_HEIGHT,
    overscan: 10,
  });
  useEffect(() => {
    if (activeRow !== undefined) {
      virtualizer.scrollToIndex(activeRow);
    }
  }, [virtualizer, activeRow]);

  const choose = (source: number, offset: number) => {
    const item = findItemAtByte(tree, source, offset);
    if (item) {
      onSelect(item);
    }
  };
  const handleKey = (event: KeyboardEvent) => {
    const step =
      event.key === "ArrowDown" || event.key === "ArrowRight"
        ? 1
        : event.key === "ArrowUp" || event.key === "ArrowLeft"
          ? -1
          : 0;
    if (step === 0 || event.ctrlKey || event.metaKey || event.altKey) {
      return;
    }
    event.preventDefault();
    // An object that is chosen starts at a word that is not chosen yet.
    let index = step > 0 ? Math.max(activeIndex, 0) : activeIndex - 1;
    for (; index >= 0 && index < words.length; index += step) {
      const word = words[index];
      const item = word && findItemAtByte(tree, word.source, word.part.start);
      if (item && item !== props.selected) {
        onSelect(item);
        return;
      }
    }
  };

  return (
    <div
      ref={frame}
      className="json-text"
      role="group"
      tabIndex={0}
      aria-label={messages.jsonText}
      onKeyDown={handleKey}
    >
      <div style={{ height: virtualizer.getTotalSize() }}>
        {virtualizer.getVirtualItems().map(({ index, start }) => {
          const line = lines[index];
          return (
            line && (
              <div
                key={index}
                className="json-line"
                style={{
                  height: ROW_HEIGHT,
                  transform: `translateY(${String(start)}px)`,
                  paddingInlineStart: `${String(line.depth * 2 + 1)}ch`,
                }}
              >
                {line.parts.map((part) => (
                  <span
                    key={part.start}
                    data-start={part.start}
                    data-word={part.isWord || undefined}
                    data-masked={
                      marks.masked.some((range) =>
                        isIn(range, line.source, part),
                      ) || undefined
                    }
                    data-selected={
                      (selected !== null &&
                        isIn(selected, line.source, part)) ||
                      undefined
                    }
                    onClick={() => {
                      if (document.getSelection()?.isCollapsed !== false) {
                        choose(line.source, part.start);
                      }
                    }}
                  >
                    {part.text}
                    {part.text === ":" && " "}
                  </span>
                ))}
              </div>
            )
          );
        })}
      </div>
    </div>
  );
}
