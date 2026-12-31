import { useQuery } from "@tanstack/react-query";
import {
  type KeyboardEvent,
  type PointerEvent,
  type ReactNode,
  useLayoutEffect,
  useRef,
  useState,
} from "react";
import { useLocation } from "react-router";

import { usePublication } from "../data/publication";
import { getStepNumber, type Step } from "../render/step";
import { describeReason } from "../popup/step-reason";
import { useTranslation } from "../ui/messages";
import type { ScenarioView } from "./resolve-link";
import { makeStepAddress } from "./step-address";
import { readStepFocus } from "./step-focus";
import { describePacketState, describePlace, describeStep } from "./step-text";
import { StepExplanation } from "./StepExplanation";
import { usePreload } from "./use-preload";
import { useStepKeys } from "./use-step-keys";

const FIRST_SHARE = 40;
const LEAST_SHARE = 25;
const MOST_SHARE = 70;
const SHARE_PER_KEY = 5;

interface StepLayoutProps {
  view: ScenarioView;
  selectedStep: Step | null;
  /** The steps that the keys go through, if they are not those of `view`. */
  keysView?: ScenarioView;
  /** One more thing to do with the chosen step, beside the button to close. */
  stepAction?: ReactNode;
  /** Change between the diagram and the list. */
  onFormToggle: () => void;
  onPhaseToggle: (phaseKey: string) => void;
  onSearchOpen: () => void;
  /** The diagram or the list. */
  children: ReactNode;
}

/** The steps, and beside them what there is to read about the chosen one. */
export function StepLayout(props: StepLayoutProps) {
  const { view, selectedStep, children } = props;
  const { messages } = useTranslation();
  const stepView = useRef<HTMLDivElement>(null);
  const [popupShare, setPopupShare] = useState(FIRST_SHARE);

  const { handleKey: handleStepKey, close } = useStepKeys({
    view: props.keysView ?? view,
    selectedStep,
    stepView,
    onFormToggle: props.onFormToggle,
    onPhaseToggle: props.onPhaseToggle,
    onSearchOpen: props.onSearchOpen,
  });
  const preload = usePreload(view);
  // The page and the popup divide the window, so both read this value.
  useLayoutEffect(() => {
    document.documentElement.style.setProperty(
      "--popup-share",
      String(popupShare),
    );
  }, [popupShare]);

  const handleKey = (event: KeyboardEvent) => {
    // In a search field, the first Escape clears the text.
    const isSearching =
      event.target instanceof HTMLInputElement && event.target.value !== "";
    if (event.key === "Escape" && selectedStep && !isSearching) {
      event.preventDefault();
      close();
      return;
    }
    handleStepKey(event);
  };

  const message = selectedStep?.kind === "message" ? selectedStep : null;
  const MessagePopup = useMessagePopup(message !== null);
  return (
    <div
      className="step-layout"
      data-popup={message !== null || undefined}
      onKeyDown={handleKey}
    >
      <div ref={stepView} className="step-view" {...preload}>
        {children}
      </div>
      {message && (
        <>
          <PopupDivider share={popupShare} onShareChange={setPopupShare} />
          {MessagePopup ? (
            <StepMessage
              MessagePopup={MessagePopup}
              view={view}
              step={message}
              action={props.stepAction}
              onClose={close}
            />
          ) : (
            <p role="status">{messages.loading}</p>
          )}
        </>
      )}
      {selectedStep && !message && (
        <StepPanel
          view={view}
          step={selectedStep}
          action={props.stepAction}
          onClose={close}
        />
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
  action: ReactNode;
  onClose: () => void;
}

function StepMessage(props: StepMessageProps) {
  const { MessagePopup, view, step, onClose } = props;
  const { messages, pickText } = useTranslation();
  const { evidence } = usePublication();
  const location = useLocation();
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
      state={
        binding
          ? describePacketState(binding, messages)
          : pack === null
            ? messages.stateNO_PACKET
            : null
      }
      reason={describeReason(
        step.observable !== false,
        view.screen,
        binding,
        pack !== null,
        messages,
      )}
      contentRev={view.scenarios.content_rev}
      address={makeStepAddress(view, step.id, evidence)}
      specKey={step.spec ?? null}
      keyIEs={step.key_ies ?? NO_KEY_IES}
      packId={pack?.pack_id ?? null}
      binding={binding}
      explanation={<StepExplanation step={step} />}
      action={props.action}
      leavesFocus={readStepFocus(location)?.focusedStepId === step.id}
      onClose={onClose}
    />
  );
}

const NO_KEY_IES: never[] = [];

interface StepPanelProps {
  view: ScenarioView;
  step: Step;
  action: ReactNode;
  onClose: () => void;
}

/** The words about a step that is not a message. */
function StepPanel({ view, step, action, onClose }: StepPanelProps) {
  const translation = useTranslation();
  return (
    <aside className="step-panel">
      <h3>{describeStep(step, view.screen, undefined, translation)}</h3>
      <StepExplanation step={step} />
      {action}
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
