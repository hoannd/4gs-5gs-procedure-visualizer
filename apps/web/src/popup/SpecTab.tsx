import {
  type ReactNode,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
} from "react";

import { usePublication } from "../data/publication";
import type { KeyIE } from "../schema/built-content-1.gen";
import type { MessageDetail } from "../schema/message-detail-1.gen";
import type { SpecEntry, SpecIEAttributes } from "../schema/spec-entry-1.gen";
import { useTranslation } from "../ui/messages";
import { usePreferences } from "../ui/preferences";
import type { IETree, TreeItem } from "./ie-tree";
import { writeNodeBytes } from "./node-text";
import {
  findIEAround,
  getAttribute,
  isForm,
  isOutsideBody,
  isUnreadable,
  listEmptyRows,
  matchEntry,
  type SpecRow,
} from "./spec-rows";

/** The values of a long list that stand in the table from the start. */
const SHOWN_VALUES = 3;
/** The bytes of an unreadable IE that stand in the table. */
const SHOWN_BYTES = 16;
/**
 * An entry with more rows than this starts closed when it has no values. A
 * browser can need seconds to draw thousands of rows.
 */
const MAX_OPEN_ROWS = 1000;

/** The message whose values stand beside the entry. */
interface SpecMessage {
  detail: MessageDetail;
  tree: IETree;
  selected: TreeItem | null;
  /** Show the node in the tab Decoded. */
  onOpen: (item: TreeItem) => void;
}

interface SpecTabProps {
  entry: SpecEntry;
  keyIEs: ReadonlyMap<string, KeyIE>;
  /** `null` when the step has no message that can be read. */
  message: SpecMessage | null;
}

/** The structure of the message in the spec, with its values (E.4.5). */
export function SpecTab({ entry, keyIEs, message }: SpecTabProps) {
  const { messages } = useTranslation();
  const { hasSpecIEs } = usePublication();
  const { source } = entry;
  const archive = getArchiveAddress(source.doc);
  return (
    <div className="spec-tab" tabIndex={0} role="group" aria-label={entry.name}>
      <p>
        <strong>{entry.name}</strong>
        <br />
        {[
          `${source.doc} v${source.version}`,
          ...(source.clause ? [`${messages.clause} ${source.clause}`] : []),
          entry.release,
        ].join(", ")}
      </p>
      {hasSpecIEs ? (
        <SpecIEs entry={entry} keyIEs={keyIEs} message={message} />
      ) : (
        <>
          <p className="notice">{messages.specWithoutIEs}</p>
          {archive !== null && (
            <p>
              <a href={archive} target="_blank" rel="noreferrer">
                {messages.specArchive}
              </a>
            </p>
          )}
        </>
      )}
    </div>
  );
}

/** The directory of 3GPP with all versions of a document. */
function getArchiveAddress(doc: string): string | null {
  const match = /^T[SR] ((\d{2})\.\d{3}(?:-\d+)?)$/.exec(doc);
  return match
    ? `https://www.3gpp.org/ftp/Specs/archive/${match[2] ?? ""}_series/${match[1] ?? ""}/`
    : null;
}

function SpecIEs({ entry, keyIEs, message }: SpecTabProps) {
  const { messages } = useTranslation();
  const showsPresentOnly = usePreferences((state) => state.showsPresentIEsOnly);
  const tree = message?.tree;
  const matched = useMemo(
    () => (tree ? matchEntry(entry.ies, tree) : null),
    [entry, tree],
  );
  const rows = useMemo(
    () => matched?.rows ?? listEmptyRows(entry.ies),
    [entry, matched],
  );
  /** The rows that a person opened or closed, against the first state. */
  const [toggled, setToggled] = useState<ReadonlySet<string>>(new Set());
  const allRows = useMemo(() => listAll(rows), [rows]);
  const current = findIEAround(message?.selected ?? null);
  const table = useRef<HTMLTableElement>(null);
  useLayoutEffect(() => {
    table.current
      ?.querySelector("[aria-current]")
      ?.scrollIntoView({ block: "nearest" });
  }, []);

  const isOpen = (row: SpecRow) =>
    (matched === null
      ? allRows.length <= MAX_OPEN_ROWS
      : // The parts of an absent IE tell nothing about this message.
        isPresent(row) || contains(row, current)) !== toggled.has(row.path);
  const listShown = (items: SpecRow[]): SpecRow[] =>
    items.flatMap((row) =>
      matched && showsPresentOnly && !isNoteworthy(row)
        ? []
        : [row, ...(isOpen(row) ? listShown(row.children) : [])],
    );
  const toggle = (row: SpecRow) => {
    setToggled((before) => {
      const after = new Set(before);
      if (!after.delete(row.path)) {
        after.add(row.path);
      }
      return after;
    });
  };

  // Each family of protocols fills other attributes (table E4-5).
  const columns = (
    [
      ["iei", messages.specIEI],
      ["format", messages.specFormat],
      ["length", messages.specLength],
      ["ie_id", messages.specIEId],
      ["criticality", messages.specCriticality],
      ["ie_type", messages.specIEType],
      ["instance", messages.specInstance],
      ["json_type", messages.specJsonType],
    ] satisfies [keyof SpecIEAttributes, string][]
  ).filter(([key]) => allRows.some(({ ie }) => ie.attrs?.[key] !== undefined));
  return (
    <>
      {!entry.generated.reviewed && (
        <p className="notice">{messages.specNotReviewed}</p>
      )}
      {message === null ? (
        <p className="muted">{messages.specWithoutValues}</p>
      ) : matched === null ? (
        <p className="notice">{messages.specNoMatch}</p>
      ) : (
        <>
          {message.detail.decode_quality === "partial" && (
            <p className="notice">{messages.specPartlyDecoded}</p>
          )}
          <PresentFilter />
        </>
      )}
      <table ref={table}>
        <thead>
          <tr>
            <th scope="col">{messages.ieName}</th>
            {matched && (
              <th scope="col" className="spec-values">
                {messages.specValue}
              </th>
            )}
            <th scope="col">{messages.presence}</th>
            <th scope="col">{messages.ieType}</th>
            {columns.map(([key, label]) => (
              <th key={key} scope="col">
                {label}
              </th>
            ))}
            <th scope="col">{messages.clause}</th>
          </tr>
        </thead>
        <tbody>
          {listShown(rows).map((row) => (
            <IERow
              key={row.path}
              row={row}
              columns={columns.map(([key]) => key)}
              keyIE={keyIEs.get(row.ie.id)}
              isOpen={isOpen(row)}
              isCurrent={current !== null && row.items.includes(current)}
              onToggle={() => {
                toggle(row);
              }}
              // An entry beside no IE has no column for the values.
              message={matched && message}
            />
          ))}
        </tbody>
        {matched && message && matched.others.length > 0 && (
          <tbody data-group="others">
            <tr>
              <th scope="rowgroup" colSpan={columns.length + 5}>
                {messages.specOthers}
                <div className="muted">{messages.specOthersHint}</div>
              </th>
            </tr>
            {matched.others.map((item) => (
              <tr key={item.path} data-state="outside">
                <td colSpan={columns.length + 5}>
                  <Value item={item} message={message} />
                </td>
              </tr>
            ))}
          </tbody>
        )}
      </table>
    </>
  );
}

function PresentFilter() {
  const { messages } = useTranslation();
  const showsPresentOnly = usePreferences((state) => state.showsPresentIEsOnly);
  const options: [boolean, string][] = [
    [false, messages.specAllIEs],
    [true, messages.specPresentIEs],
  ];
  return (
    <div className="spec-filter" role="group" aria-label={messages.specShown}>
      {options.map(([value, label]) => (
        <button
          key={label}
          type="button"
          aria-pressed={showsPresentOnly === value}
          onClick={() => {
            usePreferences.setState({ showsPresentIEsOnly: value });
          }}
        >
          {label}
        </button>
      ))}
    </div>
  );
}

interface IERowProps {
  row: SpecRow;
  columns: (keyof SpecIEAttributes)[];
  keyIE: KeyIE | undefined;
  isOpen: boolean;
  /** Whether the chosen node of the tree is in this IE. */
  isCurrent: boolean;
  onToggle: () => void;
  message: SpecMessage | null;
}

function IERow(props: IERowProps) {
  const { row, columns, keyIE, isOpen, isCurrent, onToggle, message } = props;
  const { ie } = row;
  const { messages, pickText } = useTranslation();
  const presences = {
    M: messages.presenceM,
    O: messages.presenceO,
    C: messages.presenceC,
  };
  const starLabel = [
    messages.markKeyIE,
    ...(keyIE?.why ? [pickText(keyIE.why)] : []),
  ].join(": ");
  return (
    <tr
      data-key-ie={keyIE !== undefined || undefined}
      data-state={message ? describeState(row) : undefined}
      aria-current={isCurrent || undefined}
      tabIndex={isCurrent ? -1 : undefined}
    >
      <th
        scope="row"
        style={{ paddingInlineStart: `${String(0.5 + row.level * 1.125)}rem` }}
      >
        {row.children.length > 0 && (
          <button
            type="button"
            className="spec-toggle"
            aria-expanded={isOpen}
            aria-label={(isOpen
              ? messages.specCloseRow
              : messages.specOpenRow
            ).replace("{}", () => ie.name)}
            onClick={onToggle}
          >
            {isOpen ? "▾" : "▸"}
          </button>
        )}
        {keyIE && (
          <span
            className="ie-mark"
            data-mark="key"
            role="img"
            aria-label={starLabel}
            title={starLabel}
          >
            ★
          </span>
        )}
        {ie.name}
      </th>
      {message && (
        <td className="spec-values">
          <Values row={row} message={message} />
        </td>
      )}
      <td>
        <abbr title={presences[ie.presence]}>{ie.presence}</abbr>
      </td>
      <td>{ie.type}</td>
      {columns.map((key) => (
        <td key={key}>{ie.attrs?.[key]?.toString()}</td>
      ))}
      <td>{ie.ref}</td>
    </tr>
  );
}

/** What the message has for one IE of the entry (table D5-7). */
function Values({ row, message }: { row: SpecRow; message: SpecMessage }) {
  const { messages } = useTranslation();
  const { ie, items, missingCount } = row;
  if (isForm(ie)) {
    return null;
  }
  if (isOutsideBody(ie)) {
    return (
      <span className="muted">
        {messages.specOutsideBody.replace("{}", getAttribute(ie, "in"))}
      </span>
    );
  }
  const list = (values: TreeItem[]): ReactNode =>
    values.map((item) => (
      <Value key={item.path} item={item} message={message} />
    ));
  const more = items.slice(SHOWN_VALUES);
  return (
    <>
      {list(items.slice(0, SHOWN_VALUES))}
      {more.length > 0 && (
        <details>
          <summary>
            {messages.specMoreValues.replace("{}", String(more.length))}
          </summary>
          {list(more)}
        </details>
      )}
      {missingCount > 0 ? (
        <strong className="spec-warning">
          ⚠{" "}
          {items.length === 0
            ? messages.specMissing
            : messages.specMissingInSome.replace("{}", String(missingCount))}
        </strong>
      ) : row.isUnshown ? (
        <span className="muted">{messages.specUnshown}</span>
      ) : (
        items.length === 0 && (
          <span className="muted">{messages.specAbsent}</span>
        )
      )}
    </>
  );
}

/** One IE of the message. A press on it leads to its node in the tree. */
function Value({ item, message }: { item: TreeItem; message: SpecMessage }) {
  const { messages } = useTranslation();
  const bytes = isUnreadable(item)
    ? writeNodeBytes(message.detail, item, SHOWN_BYTES)
    : null;
  return (
    <div>
      <button
        type="button"
        className="spec-value"
        title={messages.specOpenNode}
        onClick={() => {
          message.onOpen(item);
        }}
      >
        {item.node.label}
      </button>
      {bytes !== null && (
        <div className="spec-warning">
          {messages.specUnreadable}
          {bytes !== "" && (
            <>
              . {messages.specBytes}: <code>{bytes}</code>
            </>
          )}
        </div>
      )}
    </div>
  );
}

function describeState(row: SpecRow): string | undefined {
  if (row.missingCount > 0) {
    return "missing";
  }
  if (row.items.length > 0) {
    return row.items.some(isUnreadable) ? "unreadable" : "present";
  }
  return isForm(row.ie) || isOutsideBody(row.ie) || row.isUnshown
    ? undefined
    : "absent";
}

function isPresent(row: SpecRow): boolean {
  return (
    row.items.length > 0 || (isForm(row.ie) && row.children.some(isPresent))
  );
}

/** Whether the row stays in the table when absent IEs do not. */
function isNoteworthy(row: SpecRow): boolean {
  return (
    row.items.length > 0 ||
    row.missingCount > 0 ||
    row.children.some(isNoteworthy)
  );
}

function contains(row: SpecRow, item: TreeItem | null): boolean {
  return (
    item !== null &&
    (row.items.includes(item) ||
      row.children.some((child) => contains(child, item)))
  );
}

function listAll(rows: SpecRow[]): SpecRow[] {
  return rows.flatMap((row) => [row, ...listAll(row.children)]);
}
