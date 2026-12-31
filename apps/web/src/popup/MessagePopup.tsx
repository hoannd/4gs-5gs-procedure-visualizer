import "./popup.css";

import { useQuery } from "@tanstack/react-query";
import {
  type KeyboardEvent,
  type ReactNode,
  useEffectEvent,
  useId,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { useSearchParams } from "react-router";

import { usePublication } from "../data/publication";
import { StaticFileError } from "../data/static-file-error";
import type { KeyIE } from "../schema/built-content-1.gen";
import type { PackBinding } from "../schema/evidence-pack-1.gen";
import type { MessageDetail } from "../schema/message-detail-1.gen";
import type { SpecEntry } from "../schema/spec-entry-1.gen";
import { useTranslation } from "../ui/messages";
import { usePreferences } from "../ui/preferences";
import { NARROW_WINDOW, useMediaQuery } from "../ui/use-media-query";
import { listMessageRanges } from "./data-sources";
import { DecodedTab } from "./DecodedTab";
import { FileProblem } from "./FileProblem";
import { FrameFacts } from "./FrameFacts";
import { HexTab } from "./HexTab";
import { HiddenTraffic } from "./HiddenTraffic";
import {
  buildTree,
  getByteRange,
  listFirstExpanded,
  openParents,
  type TreeItem,
} from "./ie-tree";
import { mapKeyIEs } from "./key-ies";
import { describeEnds } from "./message-ends";
import {
  makeDetailQuery,
  makeFirstMessageQuery,
  makeSpecEntryQuery,
} from "./message-queries";
import { formatDelay, formatTime } from "./message-time";
import { EnclosingMessages, MessageList } from "./MessageChoice";
import { NodeActions } from "./NodeActions";
import {
  chooseTab,
  type StepAddress,
  type Tab,
  type TabAvailability,
  TABS,
} from "./popup-link";
import { PackNotes } from "./PackNotes";
import { SpecTab } from "./SpecTab";
import { StepCopies } from "./StepCopies";
import { findIEAround } from "./spec-rows";
import type { StepReason } from "./step-reason";
import { useOpenMessage } from "./use-open-message";

const WEAK_METHODS = [
  "positional",
  "window",
  "typed_weak",
  "manual",
] as const satisfies PackBinding["method"][];

const NO_KEYS: string[] = [];
const NO_KEY_IES: KeyIE[] = [];

interface MessagePopupProps {
  /** Number and label of the step. */
  title: string;
  /** Both ends, such as `eNB → MME`. */
  place: string;
  /** The same with the nodes of the trace, if the pack has them. */
  nodes: string | null;
  interfaceName: string;
  /** The state of the binding in words. */
  state: string | null;
  /** Why there is no message to read. */
  reason: StepReason | null;
  contentRev: string;
  address: StepAddress;
  specKey: string | null;
  keyIEs: KeyIE[];
  packId: string | null;
  binding: PackBinding | undefined;
  /** The words of the Content Author. */
  explanation: ReactNode;
  /** One more thing to do with the step, in the head of the popup. */
  action?: ReactNode;
  /** Whether the focus stays on the diagram when the popup opens. */
  leavesFocus: boolean;
  onClose: () => void;
}

/** The message of one step in three tabs (SAD-PSIM-001, E.4). */
export function MessagePopup(props: MessagePopupProps) {
  const { packId, binding, contentRev, onClose } = props;
  const { source } = usePublication();
  const { messages } = useTranslation();
  const [searchParams] = useSearchParams();
  const titleId = useId();
  const messageKeys = binding?.message_keys ?? NO_KEYS;
  const {
    openKey: messageKey,
    boundKey,
    chain,
    choose,
  } = useOpenMessage(packId, messageKeys);
  const isOuter = messageKey !== boundKey;

  const detail = useQuery({
    ...makeDetailQuery(source, packId ?? "", messageKey ?? ""),
    enabled: packId !== null && messageKey !== null,
  });
  // The content names the entry of the main message. The others have a type of
  // their own, which is also the key of its entry.
  const ownSpecKey =
    messageKey === messageKeys[0] ? null : detail.data?.summary.msg_type;
  const specKey = ownSpecKey ?? props.specKey;
  const entry = useQuery({
    ...makeSpecEntryQuery(source, contentRev, specKey ?? ""),
    enabled: specKey !== null,
  });

  const hasNoEntry =
    Boolean(ownSpecKey) &&
    entry.error instanceof StaticFileError &&
    entry.error.problem === "broken";
  // The author wrote about the message of the step, not about the outer one.
  const keyIEs = isOuter ? NO_KEY_IES : props.keyIEs;

  const available: TabAvailability = {
    // Some ciphered steps have no frame, but there is still a thing to tell.
    decoded: messageKey !== null || binding?.state === "CIPHERED",
    hex: messageKey !== null,
    spec: specKey !== null && !hasNoEntry,
  };
  const tab = chooseTab(searchParams.get("tab"), available);

  return (
    <PopupDialog
      titleId={titleId}
      title={props.title}
      action={props.action}
      messageKey={messageKey}
      leavesFocus={props.leavesFocus}
      onClose={onClose}
    >
      <PopupFacts {...props} detail={detail.data} isOuter={isOuter} />
      <EnclosingMessages chain={chain} openKey={messageKey} onChoose={choose} />
      <Explanation>{props.explanation}</Explanation>
      <TabBar tab={tab} available={available} />
      <div
        id={getPanelId(tab)}
        className="popup-panel"
        role="tabpanel"
        aria-labelledby={getTabId(tab)}
      >
        {!available[tab] ? (
          <p>{messages.nothingToShow}</p>
        ) : tab === "decoded" && messageKey === null ? (
          <HiddenTraffic
            place={props.place}
            nodes={props.nodes}
            connections={props.binding?.hidden_connections ?? []}
          />
        ) : tab === "spec" && !entry.data ? (
          <FileProblem error={entry.error} />
        ) : tab === "spec" && entry.data && !detail.data ? (
          // The table does not wait for a message that cannot come.
          detail.isLoading ? (
            <p role="status">{messages.loading}</p>
          ) : (
            <SpecTab
              key={specKey}
              entry={entry.data}
              keyIEs={mapKeyIEs(keyIEs, entry.data)}
              message={null}
            />
          )
        ) : // The entry names the key IEs, so the tree waits for its answer.
        detail.data && !entry.isLoading ? (
          <MessageBody
            key={`${packId ?? ""} ${messageKey ?? ""}`}
            detail={detail.data}
            entry={entry.data}
            keyIEs={keyIEs}
            tab={tab}
          />
        ) : (
          <FileProblem error={detail.error} />
        )}
      </div>
      {packId !== null && messageKeys.length > 1 && (
        <MessageList
          packId={packId}
          messageKeys={messageKeys}
          boundKey={boundKey}
          onChoose={choose}
        />
      )}
      {packId !== null && binding && (
        <PackNotes
          packId={packId}
          step={binding.step}
          messageKey={messageKey}
        />
      )}
      <footer className="popup-footer">
        {packId !== null && binding && detail.data && (
          <FrameFacts packId={packId} binding={binding} detail={detail.data} />
        )}
        <StepCopies
          title={props.title}
          place={props.place}
          interfaceName={props.interfaceName}
          state={
            [props.state, props.reason?.text]
              .filter((part) => part !== null && part !== undefined)
              .join(". ") || null
          }
          address={props.address}
          messageKey={messageKey === messageKeys[0] ? null : messageKey}
          tab={tab}
          isPrivate={packId !== null && props.address.pack === null}
        />
      </footer>
    </PopupDialog>
  );
}

interface PopupDialogProps {
  titleId: string;
  title: string;
  action: ReactNode;
  messageKey: string | null;
  leavesFocus: boolean;
  onClose: () => void;
  children: ReactNode;
}

/**
 * On a wide window the diagram stays in use beside the popup. On a narrow
 * one the popup is modal, and the browser keeps the focus inside.
 */
function PopupDialog(props: PopupDialogProps) {
  const { titleId, title, messageKey, leavesFocus, onClose, children } = props;
  const { messages } = useTranslation();
  const dialog = useRef<HTMLDialogElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const isNarrow = useMediaQuery(NARROW_WINDOW);

  const open = useEffectEvent((element: HTMLDialogElement | null) => {
    const before = document.activeElement;
    if (isNarrow) {
      element?.showModal();
    } else {
      element?.show();
    }
    // The browser moves the focus into a dialog that opens.
    const target =
      leavesFocus &&
      !isNarrow &&
      (before instanceof HTMLElement || before instanceof SVGElement)
        ? before
        : heading.current;
    target?.focus({ preventScroll: true });
  });
  useLayoutEffect(() => {
    const element = dialog.current;
    open(element);
    return () => {
      element?.close();
    };
  }, [isNarrow]);
  // The focus can be on a node or a byte of the message that goes away.
  useLayoutEffect(() => {
    if (document.activeElement === document.body) {
      heading.current?.focus({ preventScroll: true });
    }
  }, [messageKey]);

  return (
    <dialog
      ref={dialog}
      className="popup"
      aria-labelledby={titleId}
      onCancel={(event) => {
        event.preventDefault();
        onClose();
      }}
    >
      <header className="popup-header">
        <h3 ref={heading} id={titleId} tabIndex={-1}>
          {title}
        </h3>
        {props.action}
        <button type="button" onClick={onClose}>
          {messages.closePopup}
        </button>
      </header>
      {children}
    </dialog>
  );
}

/** The head of the popup (table E4-1). */
function PopupFacts(
  props: MessagePopupProps & {
    detail: MessageDetail | undefined;
    /** The message is around the one of the step. */
    isOuter: boolean;
  },
) {
  const { nodes, state, reason, binding, packId, detail, isOuter } = props;
  const summary = isOuter ? detail?.summary : undefined;
  const place = isOuter ? summary && describeEnds(summary) : props.place;
  const interfaceName = summary?.interface ?? props.interfaceName;
  const { source } = usePublication();
  const { messages } = useTranslation();
  const first = useQuery({
    ...makeFirstMessageQuery(source, packId ?? ""),
    enabled: packId !== null,
  });
  const method = isOuter
    ? undefined
    : WEAK_METHODS.find((item) => item === binding?.method);
  return (
    <>
      <dl className="popup-facts">
        {place && (
          <>
            <dt>{messages.ends}</dt>
            <dd>
              {place}
              {nodes !== null && !isOuter && (
                <span className="muted">
                  {" "}
                  ({messages.nodes}: {nodes})
                </span>
              )}
            </dd>
          </>
        )}
        <dt>{messages.interfaceAndProtocol}</dt>
        <dd>
          {interfaceName}
          {detail &&
            detail.summary.protocol !== interfaceName.toLowerCase() && (
              <>
                , <span className="protocol">{detail.summary.protocol}</span>
              </>
            )}
        </dd>
        {state !== null && (
          <>
            <dt>{messages.evidence}</dt>
            <dd>
              {state}
              {detail && `. ${messages.frame} ${String(detail.frame.number)}`}
            </dd>
          </>
        )}
        {detail && first.data && (
          <>
            <dt>{messages.time}</dt>
            <dd>
              <time title={formatTime(detail.frame.ts)}>
                +{formatDelay(detail.frame.ts - first.data.frame.ts)} ms
              </time>{" "}
              <span className="muted">{messages.sinceStart}</span>
            </dd>
          </>
        )}
      </dl>
      {reason && !isOuter && (
        <p
          className={reason.isNoteworthy ? "notice step-reason" : "step-reason"}
        >
          {reason.text}
        </p>
      )}
      {method && <p className="notice">{messages[`method${method}`]}</p>}
    </>
  );
}

function Explanation({ children }: { children: ReactNode }) {
  const { messages } = useTranslation();
  const isOpen = usePreferences((state) => state.isExplanationOpen);
  return (
    <details
      className="popup-explanation"
      open={isOpen}
      onToggle={(event) => {
        usePreferences.setState({
          isExplanationOpen: event.currentTarget.open,
        });
      }}
    >
      <summary>{messages.aboutStep}</summary>
      {children}
    </details>
  );
}

function getTabId(tab: Tab): string {
  return `popup-tab-${tab}`;
}

function getPanelId(tab: Tab): string {
  return `popup-panel-${tab}`;
}

function TabBar({ tab, available }: { tab: Tab; available: TabAvailability }) {
  const { messages } = useTranslation();
  const [, setSearchParams] = useSearchParams();
  const bar = useRef<HTMLDivElement>(null);

  const openTab = (next: Tab) => {
    setSearchParams(
      (current) => {
        current.set("tab", next);
        return current;
      },
      // The button "back" leaves the popup, not the tab (E.1.2).
      { replace: true, preventScrollReset: true },
    );
  };
  const handleKey = (event: KeyboardEvent) => {
    const usable = TABS.filter((item) => available[item]);
    const index = usable.indexOf(tab);
    const targets: Record<string, Tab | undefined> = {
      ArrowRight: usable[(index + 1) % usable.length],
      ArrowLeft: usable.at(index - 1),
      Home: usable[0],
      End: usable.at(-1),
    };
    const next = targets[event.key];
    if (next) {
      event.preventDefault();
      openTab(next);
      bar.current
        ?.querySelector<HTMLElement>(`#${CSS.escape(getTabId(next))}`)
        ?.focus();
    }
  };
  return (
    <div
      ref={bar}
      className="popup-tabs"
      role="tablist"
      aria-label={messages.tabs}
      onKeyDown={handleKey}
    >
      {TABS.map((item) => (
        <button
          key={item}
          id={getTabId(item)}
          type="button"
          role="tab"
          aria-selected={item === tab}
          aria-controls={item === tab ? getPanelId(item) : undefined}
          tabIndex={item === tab ? 0 : -1}
          disabled={!available[item]}
          title={
            available[item]
              ? undefined
              : item === "spec"
                ? messages.noSpecTab
                : messages.noPacketTab
          }
          onClick={() => {
            openTab(item);
          }}
        >
          {messages[`tab${item}`]}
        </button>
      ))}
    </div>
  );
}

interface MessageBodyProps {
  detail: MessageDetail;
  entry: SpecEntry | undefined;
  keyIEs: KeyIE[];
  tab: Tab;
}

/** The tabs share the chosen node (figure E4-2). */
function MessageBody({ detail, entry, keyIEs, tab }: MessageBodyProps) {
  const { messages } = useTranslation();
  const { hasSpecIEs } = usePublication();
  const [searchParams, setSearchParams] = useSearchParams();
  const tree = useMemo(
    () => buildTree(detail, messages.lowerLayers),
    [detail, messages.lowerLayers],
  );
  const keyIEsById = useMemo(() => mapKeyIEs(keyIEs, entry), [keyIEs, entry]);
  const keyItems = useMemo(
    () =>
      [...tree.items.values()].filter((item) =>
        keyIEsById.has(item.node.spec_ie ?? ""),
      ),
    [tree, keyIEsById],
  );
  const selected = tree.items.get(searchParams.get("ie") ?? "") ?? null;
  const [expanded, setExpanded] = useState(() =>
    listFirstExpanded(tree, selected ? [...keyItems, selected] : keyItems),
  );

  const messageRanges = useMemo(() => listMessageRanges(detail), [detail]);

  const select = (item: TreeItem, nextTab: Tab = tab) => {
    setExpanded((current) => openParents(current, [item]));
    setSearchParams(
      (current) => {
        current.set("ie", item.path);
        if (nextTab !== tab) {
          current.set("tab", nextTab);
        }
        return current;
      },
      { replace: true, preventScrollReset: true },
    );
  };
  // The button that leads to another tab goes away, so the focus goes along.
  const hasJumped = useRef(false);
  const jump = (item: TreeItem, nextTab: Tab) => {
    hasJumped.current = true;
    select(item, nextTab);
  };
  useLayoutEffect(() => {
    if (hasJumped.current) {
      hasJumped.current = false;
      const panel = document.getElementById(getPanelId(tab));
      const target =
        panel?.querySelector<HTMLElement>("[aria-current]") ??
        panel?.querySelector<HTMLElement>('[tabindex="0"]');
      target?.focus({ preventScroll: true });
    }
  }, [tab]);

  const marks = {
    pdu: messageRanges,
    keyIEs: keyItems.flatMap((item) => getByteRange(item.node) ?? []),
    masked: detail.privacy?.masked ?? [],
    ciphered: [...tree.items.values()].flatMap(({ node }) =>
      node.quality === "ciphered" ? (getByteRange(node) ?? []) : [],
    ),
    selected: selected && getByteRange(selected.node),
  };
  if (tab === "spec") {
    return (
      entry && (
        <SpecTab
          entry={entry}
          keyIEs={keyIEsById}
          message={
            // What the entry has is in the part that nobody can read.
            detail.cipher_state === "ciphered"
              ? null
              : {
                  detail,
                  tree,
                  selected,
                  onOpen: (item) => {
                    jump(item, "decoded");
                  },
                }
          }
        />
      )
    );
  }
  const ieAround = entry && hasSpecIEs ? findIEAround(selected) : null;
  return (
    <>
      {tab === "decoded" ? (
        <DecodedTab
          detail={detail}
          tree={tree}
          keyIEs={keyIEsById}
          marks={marks}
          selected={selected}
          onSelect={select}
          expanded={expanded}
          onExpandedChange={setExpanded}
        />
      ) : (
        <HexTab
          detail={detail}
          tree={tree}
          marks={marks}
          selected={selected}
          onSelect={select}
        />
      )}
      <NodeActions
        detail={detail}
        selected={selected}
        onShowInSpec={
          ieAround &&
          (() => {
            jump(ieAround, "spec");
          })
        }
      />
    </>
  );
}
