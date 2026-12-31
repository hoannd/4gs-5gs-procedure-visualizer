import type { BuiltVariant } from "../schema/built-content-1.gen";
import type { Translation } from "../ui/messages";

export interface StepName {
  /** Such as `main/s2`: the address below the binding set. */
  screenKey: string;
  id: string;
  /** Such as `2 UE Context Release Request`. */
  text: string;
}

/** Find the name of a step from its ID, such as `4g/3a/main/s2`. */
export function nameStep(
  stepId: string,
  variant: BuiltVariant,
  pickText: Translation["pickText"],
): StepName {
  const [, , screenKey = "", id = ""] = stepId.split("/");
  const step = variant.screens
    .find((item) => item.key === screenKey)
    ?.steps.find((item) => item.id === id);
  return {
    screenKey,
    id,
    text: `${id.slice(1)} ${step ? pickText(step.label) : ""}`.trim(),
  };
}
