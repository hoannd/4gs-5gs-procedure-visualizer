import type { BuiltScreen } from "../schema/built-content-1.gen";
import type { PackBinding } from "../schema/evidence-pack-1.gen";
import { describeUEState, getStepNumber, type Step } from "../render/step";
import type { Translation } from "../ui/messages";
import { makeDiagramTexts } from "./diagram-texts";

/** Where the step happens, with the labels of the lifelines. */
export function describePlace(step: Step, screen: BuiltScreen): string {
  const getLabel = (key: string) =>
    screen.lifelines.find((item) => item.key === key)?.label ?? key;
  switch (step.kind) {
    case "message":
      return `${getLabel(step.from)} → ${getLabel(step.to)}`;
    case "tunnel":
      return step.between.map(getLabel).join(" ↔ ");
    case "note":
      return step.over.map(getLabel).join(", ");
    case "action":
    case "timer":
    case "state":
      return getLabel(step.at);
  }
}

/** The state of a message in words, or `null` without evidence. */
export function describeState(
  step: Step,
  binding: PackBinding | undefined,
  messages: Translation["messages"],
): string | null {
  if (step.kind !== "message" || !binding) {
    return null;
  }
  const parts = [describePacketState(binding, messages)];
  if (binding.state === "NO_PACKET" && step.observable === false) {
    parts.push(messages.notObservable);
  }
  return parts.join(". ");
}

/** The state alone, for a place that also gives the reason. */
export function describePacketState(
  binding: PackBinding,
  messages: Translation["messages"],
): string {
  const state = messages[`state${binding.state}`];
  return binding.decode_quality === "partial"
    ? `${state}. ${messages.partlyDecoded}`
    : state;
}

/**
 * A step as one sentence, also for people who do not see the diagram. It
 * starts with the words of the drawing in their order, so a person who steers
 * by voice can say what is on the screen (WCAG 2.1, 2.5.3).
 */
export function describeStep(
  step: Step,
  screen: BuiltScreen,
  binding: PackBinding | undefined,
  translation: Translation,
): string {
  const { messages } = translation;
  const parts = [getStepNumber(step), ...listDrawnWords(step, translation)];
  const isSeveral = step.kind === "message" && binding?.state === "BOUND_MULTI";
  if (isSeveral) {
    const count = String(binding.message_keys.length);
    parts.push(messages.packetCount.replace("{}", count));
  }
  parts.push(describePlace(step, screen));
  const state = describeState(step, binding, messages);
  if (state !== null) {
    parts.push(state);
  }
  return parts.join(", ");
}

/** The words that the drawing has next to the number (`plan-step.ts`). */
function listDrawnWords(step: Step, translation: Translation): string[] {
  const { messages, pickText } = translation;
  const { timerEvents, tunnelEvents } = makeDiagramTexts(translation);
  switch (step.kind) {
    case "message":
      return [
        pickText(step.label),
        step.interface,
        ...(step.optional ? [messages.optional] : []),
      ];
    case "tunnel":
      return [pickText(step.label), tunnelEvents[step.event]];
    case "timer":
      return [step.timer, timerEvents[step.event], pickText(step.label)];
    case "state":
      return [describeUEState(step.set), pickText(step.label)];
    case "action":
    case "note":
      return [pickText(step.label)];
  }
}
