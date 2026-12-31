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

import { readFirstMessage } from "../data/message-files";
import { usePublication } from "../data/publication";
import { LoginError } from "../data/login-error";
import { StaticFileError } from "../data/static-file-error";
import type { KeyIE } from "../schema/built-content-1.gen";
import type { PackBinding } from "../schema/evidence-pack-1.gen";
import type { MessageDetail } from "../schema/message-detail-1.gen";
import type { SpecEntry } from "../schema/spec-entry-1.gen";
import { useTranslation } from "../ui/messages";
import { usePreferences } from "../ui/preferences";
import { NARROW_WINDOW, useMediaQuery } from "../ui/use-media-query";
import { DecodedTab } from "./DecodedTab";
import { HexTab } from "./HexTab";
import {
  buildTree,
  getByteRange,
  listFirstExpanded,
  openParents,
  type TreeItem,
} from "./ie-tree";
import { mapKeyIEs } from "./key-ies";
import { makeDetailQuery, makeSpecEntryQuery } from "./message-queries";
import { chooseTab, type Tab, type TabAvailability, TABS } from "./popup-link";
import { SpecTab } from "./SpecTab";

const NANOSECONDS_PER_MILLISECOND = 1e6;
const WEAK_METHODS = [
  "positional",
  "window",
  "typed_weak",
  "manual",
] as const satisfies PackBinding["method"][];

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
  contentRev: string;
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
  const { packId, binding, contentRev, specKey, onClose } = props;
  const { source } = usePublication();
  const { messages } = useTranslation();
  const [searchParams] = useSearchParams();
  const titleId = useId();
  // Several messages in one step come with R1-19. The first is the main one.
  const messageKey = binding?.message_keys[0] ?? null;

  const detail = useQuery({
    ...makeDetailQuery(source, packId ?? "", messageKey ?? ""),
    enabled: packId !== null && messageKey !== null,
  });
  const entry = useQuery({
    ...makeSpecEntryQuery(source, contentRev, specKey ?? ""),
    enabled: specKey !== null,
  });

  const available: TabAvailability = {
    decoded: messageKey !== null,
    hex: messageKey !== null,
    spec: specKey !== null,
  };
  const tab = chooseTab(searchParams.get("tab"), available);

  return (
    <PopupDialog
      titleId={titleId}
      title={props.title}
      action={props.action}
      leavesFocus={props.leavesFocus}
      onClose={onClose}
    >
      <PopupFacts {...props} detail={detail.data} />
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
        ) : tab === "spec" ? (
          entry.data ? (
            <SpecTab
              key={specKey}
              entry={entry.data}
              keyIEs={mapKeyIEs(props.keyIEs, entry.data)}
            />
          ) : (
            <FileProblem error={entry.error} />
          )
        ) : // The entry names the key IEs, so the tree waits for its answer.
        detail.data && !entry.isLoading ? (
          <MessageBody
            key={`${packId ?? ""} ${messageKey ?? ""}`}
            detail={detail.data}
            entry={entry.data}
            keyIEs={props.keyIEs}
            tab={tab}
          />
        ) : (
          <FileProblem error={detail.error} />
        )}
      </div>
    </PopupDialog>
  );
}

interface PopupDialogProps {
  titleId: string;
  title: string;
  action: ReactNode;
  leavesFocus: boolean;
  onClose: () => void;
  children: ReactNode;
}

/**
 * On a wide window the diagram stays in use beside the popup. On a narrow
 * one the popup is modal, and the browser keeps the focus inside.
 */
function PopupDialog(props: PopupDialogProps) {
  const { titleId, title, leavesFocus, onClose, children } = props;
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
  props: MessagePopupProps & { detail: MessageDetail | undefined },
) {
  const { place, nodes, interfaceName, state, binding, packId, detail } = props;
  const { source } = usePublication();
  const { messages } = useTranslation();
  const first = useQuery({
    queryKey: ["first-message", packId],
    queryFn: () => readFirstMessage(source, packId ?? ""),
    enabled: packId !== null,
    staleTime: Infinity,
  });
  const method = WEAK_METHODS.find((item) => item === binding?.method);
  return (
    <>
      <dl className="popup-facts">
        <dt>{messages.ends}</dt>
        <dd>
          {place}
          {nodes !== null && (
            <span className="muted">
              {" "}
              ({messages.nodes}: {nodes})
            </span>
          )}
        </dd>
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
      {method && <p className="notice">{messages[`method${method}`]}</p>}
    </>
  );
}

/** Nanoseconds since 1970, as UTC. */
function formatTime(ts: number): string {
  return new Date(ts / NANOSECONDS_PER_MILLISECOND).toISOString();
}

/** JSON numbers keep these times to less than one microsecond. */
function formatDelay(nanoseconds: number): string {
  return (nanoseconds / NANOSECONDS_PER_MILLISECOND).toFixed(1);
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
  tab: "decoded" | "hex";
}

/** The two tabs that share the chosen node (figure E4-2). */
function MessageBody({ detail, entry, keyIEs, tab }: MessageBodyProps) {
  const { messages } = useTranslation();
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

  const select = (item: TreeItem) => {
    setExpanded((current) => openParents(current, [item]));
    setSearchParams(
      (current) => {
        current.set("ie", item.path);
        return current;
      },
      { replace: true, preventScrollReset: true },
    );
  };
  const marks = {
    pdu: detail.pdu,
    keyIEs: keyItems.flatMap((item) => getByteRange(item.node) ?? []),
    masked: detail.privacy?.masked ?? [],
    selected: selected && getByteRange(selected.node),
  };
  return tab === "decoded" ? (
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
  );
}

/** One file is absent. The rest of the popup still works. */
function FileProblem({ error }: { error: Error | null }) {
  const { messages } = useTranslation();
  if (error === null) {
    return <p role="status">{messages.loading}</p>;
  }
  if (error instanceof LoginError && error.problem !== "unreachable") {
    return (
      <p role="alert">
        {messages.loginExpired}{" "}
        <button
          type="button"
          onClick={() => {
            // The address keeps the step, so the login comes back to it.
            window.location.reload();
          }}
        >
          {messages.logInAgain}
        </button>
      </p>
    );
  }
  if (error instanceof LoginError) {
    return <p role="alert">{messages.loginUnreachable}</p>;
  }
  if (!(error instanceof StaticFileError)) {
    return <p role="alert">{messages.problemUnknown}</p>;
  }
  return error.problem === "unreachable" ? (
    <p role="alert">{messages.problemUnreachable}</p>
  ) : (
    <p role="alert">
      {messages.problemBroken} <code>{error.path}</code>
    </p>
  );
}
