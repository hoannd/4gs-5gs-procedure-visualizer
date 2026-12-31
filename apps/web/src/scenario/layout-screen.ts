import type { DiagramInput, DiagramLayout } from "../render/diagram";
import { layoutDiagram } from "../render/layout-diagram";
import type { BuiltScreen } from "../schema/built-content-1.gen";
import type { Translation } from "../ui/messages";
import type { Generation } from "../ui/preferences";
import { makeDiagramTexts } from "./diagram-texts";
import { createTextMeasure } from "./measure-text";
import type { ScenarioView } from "./resolve-link";
import { computeMoments, describeBands } from "./screen-bands";

/** The parts of a screen that are folded or hidden. */
export type ScreenFolding = Pick<
  DiagramInput,
  "hiddenLifelines" | "collapsedGroups" | "collapsedPhases"
>;

/** The layout of a screen, for the page, for the paper and for a file. */
export function layoutScreen(
  view: Pick<ScenarioView, "variant" | "screen" | "scenarios" | "roles">,
  generation: Generation,
  folding: ScreenFolding,
  translation: Translation,
): DiagramLayout {
  const { variant, screen, scenarios, roles } = view;
  return layoutDiagram({
    ...folding,
    screen,
    bands: describeBands(
      computeMoments(variant, screen.key),
      scenarios.states,
      generation,
      translation,
    ),
    roles,
    texts: makeDiagramTexts(translation),
    measureText: createTextMeasure(),
  });
}

/** `visibility` has the lifelines that the person showed or hid. */
export function listHiddenLifelines(
  screen: BuiltScreen,
  visibility: Readonly<Record<string, boolean>>,
): ReadonlySet<string> {
  return new Set(
    screen.lifelines
      .filter((item) => !(visibility[item.key] ?? !item.collapsed))
      .map((item) => item.key),
  );
}
