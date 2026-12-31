import type { BuiltScreen } from "../schema/built-content-1.gen";
import type { PackBinding } from "../schema/evidence-pack-1.gen";
import { getStepNumber, type Step } from "../render/step";
import type { Translation } from "../ui/messages";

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

/** A step as one sentence, also for people who do not see the diagram. */
export function describeStep(
  step: Step,
  screen: BuiltScreen,
  binding: PackBinding | undefined,
  { messages, pickText }: Translation,
): string {
  const parts = [
    getStepNumber(step),
    describePlace(step, screen),
    pickText(step.label),
  ];
  if (step.kind === "message") {
    parts.push(step.interface);
    if (step.optional) {
      parts.push(messages.optional);
    }
  }
  const state = describeState(step, binding, messages);
  if (state !== null) {
    parts.push(state);
  }
  return parts.join(", ");
}
