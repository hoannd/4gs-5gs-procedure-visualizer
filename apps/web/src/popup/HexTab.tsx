import { useVirtualizer } from "@tanstack/react-virtual";
import {
  type KeyboardEvent,
  type MouseEvent,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";

import type { MessageDetail } from "../schema/message-detail-1.gen";
import { useTranslation } from "../ui/messages";
import { usePreferences } from "../ui/preferences";
import { findComparedSources, listDifferences } from "./data-sources";
import { BYTES_PER_ROW, countRows, decodeBytes } from "./hex-bytes";
import { type HexMarks, HexRow } from "./HexRow";
import {
  findItemAtByte,
  getByteRange,
  type IETree,
  listPath,
  type TreeItem,
} from "./ie-tree";
import { readDraggedBytes, writeBytes } from "./node-text";
import { SourceNote } from "./SourceNote";

const ROW_HEIGHT = 22;

const KEY_MOVES: Readonly<Record<string, number>> = {
  ArrowLeft: -1,
  ArrowRight: 1,
  ArrowUp: -BYTES_PER_ROW,
  ArrowDown: BYTES_PER_ROW,
};

interface HexTabProps {
  detail: MessageDetail;
  tree: IETree;
  marks: HexMarks;
  selected: TreeItem | null;
  onSelect: (item: TreeItem) => void;
}

/** The bytes of the message. A chosen byte chooses its node (E.4.3). */
export function HexTab(props: HexTabProps) {
  const { detail, tree, marks, selected, onSelect } = props;
  const { messages } = useTranslation();
  const first = (selected && getByteRange(selected.node)) ?? detail.pdu;
  const [cursor, setCursor] = useState({
    source: first.source,
    offset: first.offset,
  });
  const source = detail.sources.find((item) => item.id === cursor.source);
  const bytes = useMemo(() => decodeBytes(source?.bytes ?? ""), [source]);

  const wantsCompare = usePreferences((state) => state.isComparingBytes);
  const pair = useMemo(
    () => findComparedSources(detail.sources, cursor.source),
    [detail, cursor.source],
  );
  const changed = useMemo(
    () =>
      pair
        ? listDifferences(
            decodeBytes(pair.changed.bytes),
            decodeBytes(pair.original.bytes),
          )
        : undefined,
    [pair],
  );
  // No node points to the original bytes. They are at the same places as the
  // bytes that the dissector read.
  const nodeSource = pair?.changed.id ?? cursor.source;
  const shownMarks: HexMarks = {
    ...marks,
    masked: marks.masked
      .filter((range) => range.source === cursor.source)
      .map((range) => ({ ...range, source: nodeSource })),
    cursor: cursor.offset,
    changed: wantsCompare ? changed : undefined,
  };

  const frame = useRef<HTMLDivElement>(null);
  const virtualizer = useVirtualizer({
    count: countRows(bytes),
    getScrollElement: () => frame.current,
    estimateSize: () => ROW_HEIGHT,
    overscan: 10,
  });
  const cursorRow = Math.floor(cursor.offset / BYTES_PER_ROW);
  useEffect(() => {
    if (bytes.length > 0) {
      virtualizer.scrollToIndex(cursorRow);
    }
  }, [virtualizer, bytes, cursorRow]);

  const chooseByte = (offset: number) => {
    setCursor({ source: cursor.source, offset });
    const item = findItemAtByte(tree, nodeSource, offset);
    if (item) {
      onSelect(item);
    }
  };
  const handleClick = (event: MouseEvent) => {
    // The end of a drag that chose text to copy is not a click on a byte.
    if (document.getSelection()?.isCollapsed === false) {
      return;
    }
    const cell =
      event.target instanceof Element && event.target.closest("[data-offset]");
    if (cell instanceof HTMLElement) {
      chooseByte(Number(cell.dataset.offset));
    }
  };
  const handleKey = (event: KeyboardEvent) => {
    const move = KEY_MOVES[event.key];
    if (move === undefined || event.ctrlKey || event.metaKey || event.altKey) {
      return;
    }
    event.preventDefault();
    const offset = cursor.offset + move;
    if (offset >= 0 && offset < bytes.length) {
      chooseByte(offset);
    }
  };

  return (
    <>
      <div className="popup-tools">
        {detail.sources.length > 1 && (
          <label>
            {messages.dataSource}{" "}
            <select
              value={cursor.source}
              onChange={(event) => {
                const id = Number(event.target.value);
                const isPair =
                  pair?.changed.id === id || pair?.original.id === id;
                const start = marks.pdu.find((range) => range.source === id);
                setCursor({
                  source: id,
                  offset: isPair ? cursor.offset : (start?.offset ?? 0),
                });
              }}
            >
              {detail.sources.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.name} ({item.length})
                </option>
              ))}
            </select>
          </label>
        )}
        {changed && (
          <label>
            <input
              type="checkbox"
              checked={wantsCompare}
              onChange={(event) => {
                usePreferences.setState({
                  isComparingBytes: event.target.checked,
                });
              }}
            />{" "}
            {messages.compareBytes}
          </label>
        )}
        {changed && wantsCompare && (
          <span role="status">
            {messages.changedBytes.replace("{}", String(changed.size))}
          </span>
        )}
        <p className="hex-path" aria-live="polite">
          {selected
            ? listPath(selected)
                .map((item) => item.node.label)
                .join(" › ")
            : messages.chooseByte}
        </p>
        {source && <SourceNote detail={detail} source={source} />}
      </div>
      <div
        ref={frame}
        className="hex-view"
        role="group"
        tabIndex={0}
        aria-label={messages.messageBytes}
        data-source={cursor.source}
        onCopy={(event) => {
          // Without this, the copy also has the offsets and the characters.
          const range = readDraggedBytes();
          if (range) {
            event.clipboardData.setData(
              "text/plain",
              writeBytes(detail, range),
            );
            event.preventDefault();
          }
        }}
        onClick={handleClick}
        onKeyDown={handleKey}
      >
        <div style={{ height: virtualizer.getTotalSize() }}>
          {virtualizer.getVirtualItems().map(({ index, start }) => (
            <div
              key={index}
              className="hex-row"
              style={{
                height: ROW_HEIGHT,
                transform: `translateY(${String(start)}px)`,
              }}
            >
              <HexRow
                bytes={bytes}
                source={nodeSource}
                row={index}
                marks={shownMarks}
              />
            </div>
          ))}
        </div>
      </div>
    </>
  );
}
