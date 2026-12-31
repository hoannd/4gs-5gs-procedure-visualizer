import { readFileSync } from "node:fs";
import { join } from "node:path";

import { renderToStaticMarkup } from "react-dom/server";
import { format } from "prettier";
import { describe, expect, it } from "vitest";

import type { DiagramInput } from "../src/render/diagram";
import { layoutDiagram } from "../src/render/layout-diagram";
import { DiagramBody, DiagramHeader } from "../src/scenario/SequenceDiagram";
import type {
  BuiltScreen,
  BuiltVariant,
  DisplayedState,
} from "../src/schema/built-content-1.gen";
import type {
  BindingState,
  PackBinding,
} from "../src/schema/evidence-pack-1.gen";
import { HANDOVER_BANDS, makeDiagramInput } from "./diagram-input";
import { HANDOVER_SCREEN } from "./handover-screen";
import { readBuiltFile, readContentRev } from "./static-root";
import { STEP_KINDS_SCREEN } from "./step-kinds-screen";

const IDLE: DisplayedState = {
  label: { vi: "Idle" },
  color: "state-idle",
  shape: "solid",
  when: {},
};

const STYLE = ["ui/theme.css", "scenario/sequence-diagram.css"]
  .map((path) =>
    readFileSync(join(import.meta.dirname, "../src", path), "utf8"),
  )
  .join("\n");

/**
 * One file that a browser opens by itself. It takes the light or the dark
 * theme of the system, so one image covers both themes.
 */
async function drawImage(
  screen: BuiltScreen,
  bindings: ReadonlyMap<string, PackBinding> | null,
  changes: Partial<DiagramInput> = {},
): Promise<string> {
  const idleSteps = new Map(
    screen.steps
      .filter((step) => step.kind === "state")
      .map((step) => [step.id, IDLE]),
  );
  const layout = layoutDiagram(makeDiagramInput(screen, changes));
  const { width, headerHeight, bodyHeight } = layout;
  const header = renderToStaticMarkup(<DiagramHeader layout={layout} />);
  const body = renderToStaticMarkup(
    <DiagramBody
      layout={layout}
      bindings={bindings}
      displayedStates={idleSteps}
      selectedStepId={null}
      describeStep={(step) => `${step.id} ${step.label.vi}`}
      renderLink={(_step, content) => content}
    />,
  );
  const height = headerHeight + bodyHeight;
  const image = `<svg xmlns="http://www.w3.org/2000/svg" width="${String(width)}" height="${String(height)}">
<style>${STYLE}</style>
<rect width="100%" height="100%" style="fill: var(--surface)"/>
${header}
${body.replace("<svg ", `<svg y="${String(headerHeight)}" `)}
</svg>`;
  return format(image, { parser: "html", printWidth: 100 });
}

function bind(
  screen: string,
  states: Record<string, [BindingState, number, "partial"?]>,
): Map<string, PackBinding> {
  return new Map(
    Object.entries(states).map(([id, [state, count, quality]]) => [
      id,
      {
        step: `${screen}/${id}`,
        state,
        message_keys: Array.from({ length: count }, (_, i) => `${String(i)}.0`),
        method: count > 0 ? "typed" : "none",
        confidence: 1,
        ...(quality && { decode_quality: quality }),
      },
    ]),
  );
}

async function readReleaseScreen(): Promise<BuiltScreen> {
  const path = `scenario/${await readContentRev()}/4g/3a.json`;
  const { screens } = (await readBuiltFile(path)) as BuiltVariant;
  const [screen] = screens;
  if (!screen) {
    throw new Error("4g/3a has no screen");
  }
  return screen;
}

/**
 * Compare the structure of the SVG with a file (SAD-PSIM-001, G.3.5). After a
 * wanted change, `npm test -- --update` writes the files again. Look at the
 * old and the new image before you commit them.
 */
describe("Image of the diagram", () => {
  it("given 4g/3a without a pack, then the arrows are neutral", async () => {
    const image = await drawImage(await readReleaseScreen(), null);

    expect(image).not.toMatch(/<g[^>]*data-state/);
    await expect(image).toMatchFileSnapshot("expected/4g-3a-no-pack.svg");
  });

  it("given 4g/3a with a pack, then each state has its look", async () => {
    const bindings = bind("4g/3a/main", {
      s2: ["BOUND", 1],
      s3: ["BOUND_MULTI", 2],
      s4: ["BOUND", 1, "partial"],
      s6: ["CIPHERED", 1],
      s7: ["NO_PACKET", 0],
      s8: ["NO_PACKET", 0],
    });

    await expect(
      await drawImage(await readReleaseScreen(), bindings, {
        roles: { enb: "eNB-A", mme: "MME-1" },
      }),
    ).toMatchFileSnapshot("expected/4g-3a-all-states.svg");
  });

  it("given the long handover, then the image is the same", async () => {
    await expect(
      await drawImage(HANDOVER_SCREEN, null, { bands: HANDOVER_BANDS }),
    ).toMatchFileSnapshot("expected/4g-6a-handover.svg");
  });

  it("given a folded handover, then the image is the same", async () => {
    const bindings = bind("4g/6a/main", {
      s1: ["NO_PACKET", 0],
      s3: ["BOUND", 1],
      s4: ["BOUND", 1],
      s6: ["BOUND_MULTI", 2],
      s16: ["BOUND", 1],
    });

    await expect(
      await drawImage(HANDOVER_SCREEN, bindings, {
        bands: HANDOVER_BANDS,
        collapsedPhases: new Set(["preparation", "execution"]),
        collapsedGroups: new Set(["EPC"]),
      }),
    ).toMatchFileSnapshot("expected/4g-6a-handover-folded.svg");
  });

  it("given all kinds of steps, then the image is the same", async () => {
    await expect(await drawImage(STEP_KINDS_SCREEN, null)).toMatchFileSnapshot(
      "expected/step-kinds.svg",
    );
  });
});
