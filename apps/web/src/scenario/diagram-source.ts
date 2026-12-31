import type { Translation } from "../ui/messages";
import type { ScenarioView } from "./resolve-link";

/** Where a picture comes from, for a person who finds it later (E.3.8). */
export function describeSource(
  { variant, screen, scenarios, pack }: ScenarioView,
  hasStates: boolean,
  { messages, pickText }: Translation,
): string[] {
  const names = [`${variant.variant} ${pickText(variant.title)}`];
  if (variant.screens.length > 1) {
    names.push(pickText(screen.title));
  }
  const versions = [
    messages.sourceContent.replace("{}", scenarios.content_rev),
    ...(pack && hasStates
      ? [messages.sourcePack.replace("{}", pack.pack_id)]
      : []),
    messages.sourceDate.replace("{}", formatDay(new Date())),
  ];
  return [names.join(" · "), versions.join(" · ")];
}

/** The day at the place of the person, such as `2026-12-31`. */
function formatDay(date: Date): string {
  return [
    String(date.getFullYear()),
    String(date.getMonth() + 1).padStart(2, "0"),
    String(date.getDate()).padStart(2, "0"),
  ].join("-");
}

/**
 * The view for a picture that leaves the application. The names of the nodes
 * come from the trace, so a picture without states does not have them, and
 * neither does one from a raw pack.
 */
export function prepareForCopy(
  view: ScenarioView,
  hasStates: boolean,
): ScenarioView {
  const hasNodeNames =
    hasStates && view.pack?.privacy_profile === "pseudonymized";
  return hasNodeNames ? view : { ...view, roles: {} };
}
