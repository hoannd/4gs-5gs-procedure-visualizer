import type { DiagramTexts } from "../render/diagram";
import type { BuiltScreen } from "../schema/built-content-1.gen";
import type { Translation } from "../ui/messages";
import { BINDING_STATES, type PhaseDescription } from "./step-states";

/** The words of the drawing that do not come from the content. */
export function makeDiagramTexts(translation: Translation): DiagramTexts {
  const { messages, pickText } = translation;
  return {
    pickText,
    optional: messages.optional,
    describeHiddenNode: (label) => messages.hiddenNode.replace("{}", label),
    describeHiddenSteps: (count) =>
      messages.hiddenSteps.replace("{}", String(count)),
    describePhaseSteps: (count) =>
      messages.phaseSteps.replace("{}", String(count)),
    timerEvents: {
      start: messages.timerStart,
      stop: messages.timerStop,
      expire: messages.timerExpire,
    },
    tunnelEvents: {
      established: messages.tunnelEstablished,
      modified: messages.tunnelModified,
      released: messages.tunnelReleased,
      buffering: messages.tunnelBuffering,
    },
  };
}

/** The title of a phase and its states, for a screen reader. */
export function describePhase(
  { key, stepCount, counts }: PhaseDescription,
  screen: BuiltScreen,
  { messages, pickText }: Translation,
): string {
  const phase = screen.phases.find((item) => item.key === key);
  return [
    phase ? pickText(phase.title) : key,
    messages.phaseSteps.replace("{}", String(stepCount)),
    ...BINDING_STATES.filter((state) => counts && counts[state] > 0).map(
      (state) => `${messages[`state${state}`]}: ${String(counts?.[state])}`,
    ),
  ].join(", ");
}
