import { useQuery } from "@tanstack/react-query";
import {
  type KeyboardEvent,
  type PointerEvent,
  type ReactNode,
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
} from "react";
import { useNavigate, useSearchParams } from "react-router";

import { makeStepSearch } from "../popup/popup-link";
import { getStepNumber, type Step } from "../render/step";
import { useTranslation } from "../ui/messages";
import type { ScenarioView } from "./resolve-link";
import { describePlace, describeState, describeStep } from "./step-text";
import { StepExplanation } from "./StepExplanation";

const FIRST_SHARE = 40;
const LEAST_SHARE = 25;
const MOST_SHARE = 70;
const SHARE_PER_KEY = 5;

interface StepLayoutProps {
  view: ScenarioView;
  selectedStep: Step | null;
  /** The diagram or the list. */
  children: ReactNode;
}

/** The steps, and beside them what there is to read about the chosen one. */
export function StepLayout({ view, selectedStep, children }: StepLayoutProps) {
  const { messages } = useTranslation();
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const layout = useRef<HTMLDivElement>(null);
  const closedStepId = useRef<string | null>(null);
  const [popupShare, setPopupShare] = useState(FIRST_SHARE);

  const close = () => {
    closedStepId.current = selectedStep?.id ?? null;
    void navigate(makeStepSearch(searchParams, null), {
      preventScrollReset: true,
    });
  };
  // The page and the popup divide the window, so both read this value.
  useLayoutEffect(() => {
    document.documentElement.style.setProperty(
      "--popup-share",
      String(popupShare),
    );
  }, [popupShare]);
  // The focus goes back to the step (table E1-5), also when the person went
  // to another step while the popup was open.
  useEffect(() => {
    if (selectedStep === null && closedStepId.current !== null) {
      const step = `[data-step="${CSS.escape(closedStepId.current)}"]`;
      closedStepId.current = null;
      layout.current
        ?.querySelector<HTMLAnchorElement>(`${step} a, a${step}`)
        ?.focus();
    }
  }, [selectedStep]);

  const handleKey = (event: KeyboardEvent) => {
    // In a search field, the first Escape clears the text.
    const isSearching =
      event.target instanceof HTMLInputElement && event.target.value !== "";
    if (event.key === "Escape" && selectedStep && !isSearching) {
      event.preventDefault();
      close();
    }
  };

  const message = selectedStep?.kind === "message" ? selectedStep : null;
  const MessagePopup = useMessagePopup(message !== null);
  return (
    <div
      ref={layout}
      className="step-layout"
      data-popup={message !== null || undefined}
      onKeyDown={handleKey}
    >
      <div className="step-view">{children}</div>
      {message && (
        <>
          <PopupDivider share={popupShare} onShareChange={setPopupShare} />
          {MessagePopup ? (
            <StepMessage
              MessagePopup={MessagePopup}
              view={view}
              step={message}
              onClose={close}
            />
          ) : (
            <p role="status">{messages.loading}</p>
          )}
        </>
      )}
      {selectedStep && !message && (
        <StepPanel view={view} step={selectedStep} onClose={close} />
      )}
    </div>
  );
}

/**
 * The popup is a separate part of the application, which loads as soon as the
 * steps are on the page. `lazy` is not used here: it always shows its fallback
 * first, and React then keeps that for 300 ms, the whole limit of QR-01.
 */
function useMessagePopup(isNeeded: boolean) {
  const { data } = useQuery({
    queryKey: ["message-popup-module"],
    queryFn: () => import("../popup/MessagePopup"),
    staleTime: Infinity,
    structuralSharing: false,
    // Without the popup, the steps are still of use.
    throwOnError: isNeeded,
  });
  return data?.MessagePopup;
}

interface StepMessageProps {
  MessagePopup: NonNullable<ReturnType<typeof useMessagePopup>>;
  view: ScenarioView;
  step: Extract<Step, { kind: "message" }>;
  onClose: () => void;
}

function StepMessage(props: StepMessageProps) {
  const { MessagePopup, view, step, onClose } = props;
  const { messages, pickText } = useTranslation();
  const { roles, pack } = view;
  const binding = view.bindings.get(step.id);
  const from = roles[step.from];
  const to = roles[step.to];
  const place = describePlace(step, view.screen);
  const nodes = from && to ? `${from} → ${to}` : null;
  return (
    <MessagePopup
      title={`${getStepNumber(step)} ${pickText(step.label)}`}
      place={place}
      nodes={nodes === place ? null : nodes}
      interfaceName={step.interface}
      state={describeState(step, binding, messages)}
      contentRev={view.scenarios.content_rev}
      specKey={step.spec ?? null}
      keyIEs={step.key_ies ?? NO_KEY_IES}
      packId={pack?.pack_id ?? null}
      binding={binding}
      explanation={<StepExplanation step={step} />}
      onClose={onClose}
    />
  );
}

const NO_KEY_IES: never[] = [];

interface StepPanelProps {
  view: ScenarioView;
  step: Step;
  onClose: () => void;
}

/** The words about a step that is not a message. */
function StepPanel({ view, step, onClose }: StepPanelProps) {
  const translation = useTranslation();
  return (
    <aside className="step-panel">
      <h3>{describeStep(step, view.screen, undefined, translation)}</h3>
      <StepExplanation step={step} />
      <button type="button" onClick={onClose}>
        {translation.messages.closeStep}
      </button>
    </aside>
  );
}

interface PopupDividerProps {
  /** Width of the popup in percent. */
  share: number;
  onShareChange: (share: number) => void;
}

/** The line that a person drags to give the popup more or less width. */
function PopupDivider({ share, onShareChange }: PopupDividerProps) {
  const { messages } = useTranslation();
  const change = (value: number) => {
    onShareChange(Math.min(Math.max(value, LEAST_SHARE), MOST_SHARE));
  };
  const drag = (event: PointerEvent<HTMLDivElement>) => {
    if (event.currentTarget.hasPointerCapture(event.pointerId)) {
      const { clientWidth } = document.documentElement;
      change(Math.round((1 - event.clientX / clientWidth) * 100));
    }
  };
  return (
    <div
      className="popup-divider"
      role="separator"
      tabIndex={0}
      aria-orientation="vertical"
      aria-label={messages.popupWidth}
      aria-valuenow={share}
      aria-valuemin={LEAST_SHARE}
      aria-valuemax={MOST_SHARE}
      onPointerDown={(event) => {
        event.preventDefault();
        event.currentTarget.setPointerCapture(event.pointerId);
      }}
      onPointerMove={drag}
      onKeyDown={(event) => {
        if (event.key === "ArrowLeft") {
          change(share + SHARE_PER_KEY);
        } else if (event.key === "ArrowRight") {
          change(share - SHARE_PER_KEY);
        }
      }}
    />
  );
}
