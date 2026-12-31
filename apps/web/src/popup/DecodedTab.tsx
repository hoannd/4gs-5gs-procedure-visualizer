import { useVirtualizer, defaultRangeExtractor } from "@tanstack/react-virtual";
import {
  type KeyboardEvent,
  type ReactNode,
  useEffect,
  useId,
  useMemo,
  useRef,
  useState,
} from "react";

import type { KeyIE } from "../schema/built-content-1.gen";
import type { DetailNode, MessageDetail } from "../schema/message-detail-1.gen";
import { useTranslation } from "../ui/messages";
import { usePreferences } from "../ui/preferences";
import { BYTES_PER_ROW, countRows, decodeBytes } from "./hex-bytes";
import { type HexMarks, HexRow } from "./HexRow";
import { JsonText } from "./JsonText";
import {
  findRows,
  type IETree,
  listRows,
  type TreeItem,
  type TreeRow,
} from "./ie-tree";

const ROW_HEIGHT = 24;
const STRIP_ROWS = 4;

interface DecodedTabProps {
  detail: MessageDetail;
  tree: IETree;
  keyIEs: ReadonlyMap<string, KeyIE>;
  marks: HexMarks;
  selected: TreeItem | null;
  onSelect: (item: TreeItem) => void;
  expanded: ReadonlySet<string>;
  onExpandedChange: (expanded: ReadonlySet<string>) => void;
}

/** The tree of IEs, and the bytes of the chosen node below it (E.4.2). */
export function DecodedTab(props: DecodedTabProps) {
  const { detail, tree, expanded, marks } = props;
  const { messages } = useTranslation();
  const [searchText, setSearchText] = useState("");
  const wanted = searchText.trim();
  const rows = useMemo(
    () => (wanted ? findRows(tree, wanted) : listRows(tree, expanded)),
    [tree, wanted, expanded],
  );
  const hasText = detail.bodies !== undefined;
  const isText = usePreferences((state) => state.isBodyText) && hasText;
  const textChoice = hasText && (
    <label>
      <input
        type="checkbox"
        checked={isText}
        onChange={(event) => {
          usePreferences.setState({ isBodyText: event.target.checked });
        }}
      />{" "}
      {messages.bodyAsText}
    </label>
  );
  if (isText) {
    return (
      <>
        <div className="popup-tools">{textChoice}</div>
        <JsonText
          detail={detail}
          tree={tree}
          marks={marks}
          selected={props.selected}
          onSelect={props.onSelect}
        />
        <HexStrip detail={detail} marks={marks} />
      </>
    );
  }
  return (
    <>
      <div className="popup-tools">
        <input
          type="search"
          aria-label={messages.searchTree}
          placeholder={messages.searchTree}
          value={searchText}
          onChange={(event) => {
            setSearchText(event.target.value);
          }}
        />
        {wanted && (
          <span role="status">
            {messages.searchCount.replace(
              "{}",
              String(rows.filter((row) => row.isMatch).length),
            )}
          </span>
        )}
        {textChoice}
      </div>
      <Tree {...props} rows={rows} canClose={!wanted} />
      <HexStrip detail={detail} marks={marks} />
    </>
  );
}

interface TreeProps extends DecodedTabProps {
  rows: TreeRow[];
  /** While a person searches, the search decides what is open. */
  canClose: boolean;
}

function Tree(props: TreeProps) {
  const { rows, selected, onSelect, expanded, onExpandedChange } = props;
  const { messages } = useTranslation();
  const id = useId();
  const frame = useRef<HTMLDivElement>(null);
  const [activePath, setActivePath] = useState(selected?.path ?? "0");
  const foundIndex = rows.findIndex((row) => row.item.path === activePath);
  const activeIndex = Math.max(foundIndex, 0);
  const active = rows[activeIndex];

  const virtualizer = useVirtualizer({
    count: rows.length,
    getScrollElement: () => frame.current,
    estimateSize: () => ROW_HEIGHT,
    getItemKey: (index) => rows[index]?.item.path ?? index,
    overscan: 10,
    // A screen reader needs the active row, also when it is out of view.
    rangeExtractor: (range) =>
      [...new Set([...defaultRangeExtractor(range), activeIndex])]
        .filter((index) => index < rows.length)
        .sort((first, second) => first - second),
  });
  useEffect(() => {
    if (rows.length > 0) {
      virtualizer.scrollToIndex(activeIndex);
    }
  }, [virtualizer, activeIndex, rows.length]);

  const toggle = (row: TreeRow) => {
    const next = new Set(expanded);
    if (row.isExpanded) {
      next.delete(row.item.path);
    } else {
      next.add(row.item.path);
    }
    onExpandedChange(next);
  };
  const canToggle = (row: TreeRow) =>
    props.canClose && row.item.children.length > 0;
  const moveTo = (index: number) => {
    const row = rows[Math.min(Math.max(index, 0), rows.length - 1)];
    if (row) {
      setActivePath(row.item.path);
    }
  };
  const handleKey = (event: KeyboardEvent) => {
    if (!active || event.ctrlKey || event.metaKey || event.altKey) {
      return;
    }
    switch (event.key) {
      case "ArrowDown":
        moveTo(activeIndex + 1);
        break;
      case "ArrowUp":
        moveTo(activeIndex - 1);
        break;
      case "Home":
        moveTo(0);
        break;
      case "End":
        moveTo(rows.length - 1);
        break;
      case "ArrowRight":
        if (active.isExpanded) {
          moveTo(activeIndex + 1);
        } else if (canToggle(active)) {
          toggle(active);
        }
        break;
      case "ArrowLeft":
        if (active.isExpanded && canToggle(active)) {
          toggle(active);
        } else if (active.item.parent) {
          setActivePath(active.item.parent.path);
        }
        break;
      case "Enter":
      case " ":
        onSelect(active.item);
        break;
      default:
        return;
    }
    event.preventDefault();
  };

  return (
    <div
      ref={frame}
      className="ie-tree"
      role="tree"
      tabIndex={0}
      aria-label={messages.ieTree}
      aria-activedescendant={active && `${id}-${active.item.path}`}
      onKeyDown={handleKey}
    >
      <div role="none" style={{ height: virtualizer.getTotalSize() }}>
        {virtualizer.getVirtualItems().map(({ index, start }) => {
          const row = rows[index];
          if (!row) {
            return null;
          }
          const { item } = row;
          const { node } = item;
          return (
            <div
              key={item.path}
              id={`${id}-${item.path}`}
              className="ie-row"
              role="treeitem"
              aria-level={item.level}
              aria-posinset={item.position}
              aria-setsize={item.siblingCount}
              aria-selected={item === selected}
              aria-expanded={
                item.children.length > 0 ? row.isExpanded : undefined
              }
              data-active={row === active || undefined}
              data-match={row.isMatch || undefined}
              data-kind={node.kind}
              style={{
                height: ROW_HEIGHT,
                transform: `translateY(${String(start)}px)`,
                paddingInlineStart: `${String((item.level - 1) * 1.125)}rem`,
              }}
              onClick={() => {
                setActivePath(item.path);
                onSelect(item);
              }}
            >
              <span
                className="ie-toggle"
                aria-hidden="true"
                onClick={(event) => {
                  if (canToggle(row)) {
                    event.stopPropagation();
                    setActivePath(item.path);
                    toggle(row);
                  }
                }}
              >
                {item.children.length > 0 && (row.isExpanded ? "▾" : "▸")}
              </span>
              <NodeMarks
                node={node}
                keyIE={props.keyIEs.get(node.spec_ie ?? "")}
              />
              <span className="ie-label" title={node.field ?? undefined}>
                {node.label}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

/** The marks of table E4-2 that the message detail has. */
function NodeMarks({
  node,
  keyIE,
}: {
  node: DetailNode;
  keyIE: KeyIE | undefined;
}) {
  const { messages, pickText } = useTranslation();
  return (
    <>
      {keyIE && (
        <Mark
          kind="key"
          text={
            keyIE.why
              ? `${messages.markKeyIE}: ${pickText(keyIE.why)}`
              : messages.markKeyIE
          }
        >
          ★
        </Mark>
      )}
      {node.quality === "malformed" && (
        <Mark kind="malformed" text={messages.markMalformed}>
          ⚠
        </Mark>
      )}
      {node.quality === "unknown" && (
        <Mark kind="unknown" text={messages.markUnknown}>
          ?
        </Mark>
      )}
      {node.quality === "ciphered" && (
        <Mark kind="ciphered" text={messages.markCiphered}>
          🔒
        </Mark>
      )}
      {node.masked && (
        <Mark kind="masked" text={messages.markMasked}>
          ▨
        </Mark>
      )}
    </>
  );
}

interface MarkProps {
  kind: string;
  text: string;
  children: ReactNode;
}

function Mark({ kind, text, children }: MarkProps) {
  return (
    <span
      className="ie-mark"
      data-mark={kind}
      role="img"
      aria-label={text}
      title={text}
    >
      {children}
    </span>
  );
}

/** Some rows of bytes around the chosen node (E.4.3). */
function HexStrip({
  detail,
  marks,
}: {
  detail: MessageDetail;
  marks: HexMarks;
}) {
  const { messages } = useTranslation();
  const range = marks.selected ?? detail.pdu;
  const source = detail.sources.find((item) => item.id === range.source);
  const bytes = useMemo(() => decodeBytes(source?.bytes ?? ""), [source]);
  const rowCount = countRows(bytes);
  const firstRow = Math.max(
    0,
    Math.min(
      Math.floor(range.offset / BYTES_PER_ROW) - 1,
      rowCount - STRIP_ROWS,
    ),
  );
  const rows = Array.from(
    { length: Math.min(STRIP_ROWS, rowCount) },
    (_, index) => firstRow + index,
  );
  return (
    <div
      className="hex-strip"
      role="group"
      tabIndex={0}
      aria-label={messages.nearBytes}
    >
      {rows.map((row) => (
        <div key={row} className="hex-row">
          <HexRow bytes={bytes} source={range.source} row={row} marks={marks} />
        </div>
      ))}
    </div>
  );
}
