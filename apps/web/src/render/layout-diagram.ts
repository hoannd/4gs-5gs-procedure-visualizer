import type { DiagramInput, DiagramLayout } from "./diagram";
import { Grid } from "./grid";
import { layoutBody } from "./layout-body";
import { layoutHeader } from "./layout-header";

/**
 * Compute the place of each element of a screen (SAD-PSIM-001, E.3.1).
 *
 * The same input always gives the same numbers. A pack does not change the
 * place of a step: only the names of the nodes in the header come from it.
 */
export function layoutDiagram(input: DiagramInput): DiagramLayout {
  const grid = new Grid(input);
  const header = layoutHeader(input, grid);
  const body = layoutBody(input, grid);
  return { width: grid.width, ...header, ...body };
}
