import { describe, expect, it } from "vitest";

import type {
  Box,
  DiagramInput,
  DiagramLayout,
  StepLayout,
} from "../src/render/diagram";
import { layoutDiagram } from "../src/render/layout-diagram";
import { describeUEState } from "../src/render/step";
import {
  estimateTextWidth,
  TEXT_STYLES,
  type TextLine,
  wrapText,
} from "../src/render/text";
import type {
  BuiltScreen,
  BuiltVariant,
} from "../src/schema/built-content-1.gen";
import { HANDOVER_BANDS, makeDiagramInput } from "./diagram-input";
import { readRealVariant } from "./real-content";
import { HANDOVER_SCREEN } from "./handover-screen";
import { readBuiltFile, readContentRev } from "./static-root";
import { STEP_KINDS_SCREEN } from "./step-kinds-screen";

function layout(screen: BuiltScreen, ...hidden: string[]): DiagramLayout {
  return layoutDiagram(
    makeDiagramInput(screen, { hiddenLifelines: new Set(hidden) }),
  );
}

/** The handover with some phases and some groups folded. */
function fold(
  phases: string[],
  groups: string[],
  changes: Partial<DiagramInput> = {},
): DiagramLayout {
  return layoutDiagram(
    makeDiagramInput(HANDOVER_SCREEN, {
      collapsedPhases: new Set(phases),
      collapsedGroups: new Set(groups),
      bands: HANDOVER_BANDS,
      ...changes,
    }),
  );
}

function listChoices(keys: string[]): string[][] {
  return Array.from({ length: 2 ** keys.length }, (_, choice) =>
    keys.filter((_key, index) => choice & (2 ** index)),
  );
}

function getBox({ role, x, y, width }: TextLine): Box {
  const { size } = TEXT_STYLES[role];
  return { x, y: y - size, width, height: size * 1.25 };
}

function overlaps(left: Box, right: Box): boolean {
  return (
    left.x < right.x + right.width &&
    right.x < left.x + left.width &&
    left.y < right.y + right.height &&
    right.y < left.y + left.height
  );
}

/** Pairs of texts on top of each other, and texts outside the drawing. */
function listFaults(diagram: DiagramLayout): string[] {
  const header = [
    ...diagram.groups.flatMap((item) => item.texts),
    ...diagram.lifelines.flatMap((item) => item.texts),
  ];
  const body = [
    ...diagram.phases.flatMap((item) => item.texts),
    ...diagram.hidden.flatMap((item) => item.texts),
    ...diagram.steps.flatMap((item) => item.texts),
    ...diagram.bands.flatMap((item) => item.texts),
  ];
  const summaries = diagram.phases.flatMap((item) => item.summary ?? []);
  const faults: string[] = [];
  for (const summary of summaries) {
    if (summary.x + summary.width > diagram.width) {
      faults.push("a summary is outside");
    }
    for (const line of body) {
      if (overlaps(summary, getBox(line))) {
        faults.push(`summary / ${line.text}`);
      }
    }
  }
  for (const [lines, height] of [
    [header, diagram.headerHeight],
    [body, diagram.bodyHeight],
  ] as const) {
    for (const [index, line] of lines.entries()) {
      const box = getBox(line);
      if (
        box.x < 0 ||
        box.y < 0 ||
        box.x + box.width > diagram.width ||
        box.y + box.height > height
      ) {
        faults.push(`${line.text} is outside`);
      }
      for (const other of lines.slice(index + 1)) {
        if (overlaps(box, getBox(other))) {
          faults.push(`${line.text} / ${other.text}`);
        }
      }
    }
  }
  return faults;
}

function getStep(diagram: DiagramLayout, id: string): StepLayout {
  const found = diagram.steps.find((item) => item.step.id === id);
  if (!found) {
    throw new Error(`the diagram does not show ${id}`);
  }
  return found;
}

function getArrow(diagram: DiagramLayout, id: string) {
  const { shape, texts } = getStep(diagram, id);
  if (shape.kind !== "arrow") {
    throw new Error(`${id} is not an arrow`);
  }
  return { ...shape, words: texts.map((line) => line.text).join(" ") };
}

function getX(diagram: DiagramLayout, key: string): number | undefined {
  return diagram.lifelines.find((item) => item.key === key)?.x;
}

describe("layoutDiagram", () => {
  it.each([
    ["the handover 4g/6a", HANDOVER_SCREEN],
    ["all kinds of steps", STEP_KINDS_SCREEN],
  ])(
    "given %s, when any lifelines are hidden, then no labels overlap",
    (_, screen) => {
      const keys = screen.lifelines.map((item) => item.key);
      for (const hidden of listChoices(keys)) {
        expect(listFaults(layout(screen, ...hidden)), hidden.join()).toEqual(
          [],
        );
      }
    },
  );

  it("given 4g/3a, then no labels overlap and each step has a row", async () => {
    const path = `scenario/${await readContentRev()}/4g/3a.json`;
    const { screens } = (await readBuiltFile(path)) as BuiltVariant;
    const [screen] = screens;
    if (!screen) {
      throw new Error("4g/3a has no screen");
    }

    const diagram = layout(screen);

    expect(listFaults(diagram)).toEqual([]);
    expect(diagram.steps.map((item) => item.step.id)).toEqual(
      screen.steps.map((item) => item.id),
    );
  });

  it("given the handover, then labels stay between the ends", () => {
    for (const { shape, texts } of layout(HANDOVER_SCREEN).steps) {
      if (shape.kind === "arrow") {
        const left = Math.min(shape.fromX, shape.toX);
        const right = Math.max(shape.fromX, shape.toX);
        for (const line of texts) {
          expect(line.x).toBeGreaterThan(left);
          expect(line.x + line.width).toBeLessThan(right);
        }
        const labels = texts.filter((line) => line.role === "message");
        expect(labels.length).toBeLessThanOrEqual(2);
      }
    }
  });

  it("given the handover, then rows do not overlap", () => {
    const { steps } = layout(HANDOVER_SCREEN);

    for (const [index, { area }] of steps.entries()) {
      const next = steps[index + 1];
      if (next) {
        expect(area.y + area.height).toBeLessThanOrEqual(next.area.y);
      }
    }
  });

  it("given phases, then each frame holds exactly its own steps", () => {
    const { phases, steps } = layout(HANDOVER_SCREEN);

    const counts = phases.map(
      ({ box }) =>
        steps.filter(
          ({ area }) =>
            area.y >= box.y && area.y + area.height <= box.y + box.height,
        ).length,
    );

    expect(counts).toEqual([8, 7, 9]);
  });

  it("given the same input, then the numbers are the same", () => {
    expect(layout(HANDOVER_SCREEN)).toEqual(layout(HANDOVER_SCREEN));
  });

  it("given nodes of a pack, then the steps keep their places", () => {
    const roles = { source_enb: "eNB-A", target_enb: "eNB-B" };

    const diagram = layoutDiagram(makeDiagramInput(HANDOVER_SCREEN, { roles }));

    expect(diagram.steps).toEqual(layout(HANDOVER_SCREEN).steps);
    expect(diagram.lifelines[1]?.texts.map((line) => line.text)).toEqual([
      "Source eNB",
      "eNB-A",
    ]);
  });

  it("given two groups, then each frame holds its lifelines", () => {
    const diagram = layout(HANDOVER_SCREEN);

    expect(
      diagram.groups.map(({ x, width }) =>
        diagram.lifelines
          .filter((item) => item.x > x && item.x < x + width)
          .map((item) => item.key),
      ),
    ).toEqual([
      ["ue", "source_enb", "target_enb"],
      ["mme", "sgw"],
    ]);
  });
});

const PHASES = HANDOVER_SCREEN.phases.map((item) => item.key);
const GROUPS = ["E-UTRAN", "EPC"];

describe("Folding", () => {
  it("given any fold with bands, then no labels overlap", () => {
    const lifelines = HANDOVER_SCREEN.lifelines.map((item) => item.key);
    for (const phases of listChoices(PHASES)) {
      for (const groups of listChoices(GROUPS)) {
        for (const hidden of listChoices(lifelines)) {
          const diagram = fold(phases, groups, {
            hiddenLifelines: new Set(hidden),
          });

          expect(
            listFaults(diagram),
            [...phases, ...groups, ...hidden].join(),
          ).toEqual([]);
        }
      }
    }
  });

  it("given a collapsed phase, then one row tells about its steps", () => {
    const open = fold([], []);
    const diagram = fold(["preparation"], []);

    const [phase, next] = diagram.phases;
    expect(phase?.texts.map((line) => line.text)).toEqual([
      "Preparation",
      "8 bước",
    ]);
    expect(phase?.stepIds).toHaveLength(8);
    expect(phase?.summary).not.toBeNull();
    expect(next?.summary).toBeNull();
    expect(diagram.steps.map((item) => item.step.id)).toEqual(
      open.steps.slice(8).map((item) => item.step.id),
    );
    expect(diagram.hidden).toEqual([]);
    expect(diagram.bodyHeight).toBeLessThan(open.bodyHeight);
    expect(diagram.width).toBe(open.width);
  });

  it("given a collapsed group, then it is one column", () => {
    const diagram = fold([], ["EPC"]);

    expect(diagram.lifelines.map((item) => item.members)).toEqual([
      ["ue"],
      ["source_enb"],
      ["target_enb"],
      ["mme", "sgw"],
    ]);
    const x = diagram.lifelines[3]?.x;
    // One end in the group: the arrow goes to the column of the group.
    expect(getArrow(diagram, "s3").toX).toBe(x);
    expect(getArrow(diagram, "s20").fromX).toBe(x);
    // Both ends in the group: the mark is on the column of the group.
    expect(diagram.hidden.map((item) => item.stepId)).toEqual([
      "s7",
      "s17",
      "s23",
    ]);
    const [line] = diagram.hidden[0]?.texts ?? [];
    expect(line?.text).toBe("2 bước đang ẩn");
    expect((line?.x ?? 0) + (line?.width ?? 0) / 2).toBe(x);
  });

  it("given a hidden end, then the arrow leaves the group", () => {
    const diagram = fold([], ["E-UTRAN"], {
      hiddenLifelines: new Set(["mme"]),
    });

    expect(getArrow(diagram, "s3").words).toContain("MME đang ẩn");
  });

  it("given a group with one visible lifeline, then it stays", () => {
    const diagram = fold([], ["EPC"], { hiddenLifelines: new Set(["sgw"]) });

    expect(diagram.lifelines.at(-1)?.texts[0]?.text).toBe("MME");
    expect(diagram.groups.at(-1)?.marker).toBeNull();
  });
});

describe("Bands", () => {
  it("given tunnels, then a line joins the lifelines it knows", () => {
    const diagram = fold([], []);
    const [enter, leave] = diagram.bands;

    expect(enter?.tunnels).toMatchObject([
      {
        left: getX(diagram, "source_enb"),
        right: getX(diagram, "sgw"),
        event: "established",
      },
    ]);
    expect(leave?.tunnels[0]?.left).toBe(getX(diagram, "target_enb"));
    expect(enter?.texts.map((line) => line.text)).toContain(
      "S5 bearer: đã thiết lập",
    );
  });

  it("given an end that is hidden, then only the words tell it", () => {
    const [enter] = fold([], [], {
      hiddenLifelines: new Set(["sgw"]),
    }).bands;

    expect(enter?.tunnels).toEqual([]);
    expect(enter?.texts.map((line) => line.text)).toContain(
      "S1 bearer: đã thiết lập",
    );
  });
});

describe("Arrows", () => {
  it("given a message, then the arrow goes from its sender to its receiver", () => {
    const diagram = layout(HANDOVER_SCREEN);

    expect(getArrow(diagram, "s3")).toMatchObject({
      fromX: getX(diagram, "source_enb"),
      toX: getX(diagram, "mme"),
      words: "3 Handover Required S1-MME",
    });
    expect(getArrow(diagram, "s4")).toMatchObject({
      fromX: getX(diagram, "mme"),
      toX: getX(diagram, "target_enb"),
    });
  });

  it("given an optional message, then the label tells it", () => {
    expect(getArrow(layout(HANDOVER_SCREEN), "s7").words).toBe(
      "7 Create Indirect Data Forwarding Tunnel Request S11 · tuỳ chọn",
    );
  });

  it("given a node between, then the arrow stops only when it is shown", () => {
    const diagram = layout(STEP_KINDS_SCREEN);

    expect(getArrow(diagram, "s1").stops).toEqual([getX(diagram, "b")]);
    expect(getArrow(layout(STEP_KINDS_SCREEN, "b"), "s1").stops).toEqual([]);
  });
});

describe("Messages that go through a node", () => {
  const [first] = HANDOVER_SCREEN.steps;
  const nas: BuiltScreen = {
    ...HANDOVER_SCREEN,
    phases: [],
    steps:
      first?.kind === "message"
        ? [{ ...first, to: "mme", interface: "NAS", through: "target_enb" }]
        : [],
  };

  it("given two stations, then the mark is on the one of the step", () => {
    const diagram = layout(nas);

    expect(getArrow(diagram, "s1").passedX).toBe(getX(diagram, "target_enb"));
  });

  it("given a hidden station, then there is no mark", () => {
    expect(getArrow(layout(nas, "target_enb"), "s1").passedX).toBeNull();
  });
});

describe("Hidden lifelines (table E3-2)", () => {
  it("given a hidden receiver, then a short arrow points to its side", () => {
    const diagram = layout(HANDOVER_SCREEN, "target_enb");
    const { fromX, toX, words } = getArrow(diagram, "s4");

    expect(fromX).toBe(getX(diagram, "mme"));
    expect(toX).toBeLessThan(fromX);
    expect(toX).toBeGreaterThan(getX(diagram, "source_enb") ?? Infinity);
    expect(words).toContain("Target eNB đang ẩn");
  });

  it("given a hidden sender, then a short arrow comes from its side", () => {
    const diagram = layout(HANDOVER_SCREEN, "sgw");
    const { fromX, toX } = getArrow(diagram, "s8");

    expect(toX).toBe(getX(diagram, "mme"));
    expect(fromX).toBeGreaterThan(toX);
    expect(fromX).toBeLessThan(diagram.width);
  });

  it("given steps without a visible end, then marks count them", () => {
    const diagram = layout(HANDOVER_SCREEN, "mme", "sgw");

    expect(
      diagram.hidden.map((item) => [item.stepId, item.texts[0]?.text]),
    ).toEqual([
      ["s7", "2 bước đang ẩn"],
      ["s17", "2 bước đang ẩn"],
      ["s23", "2 bước đang ẩn"],
    ]);
    expect(getArrow(diagram, "s9").words).toMatch(/^9 Handover Command/);
  });

  it("given no visible lifeline, then all steps are in the marks", () => {
    const keys = HANDOVER_SCREEN.lifelines.map((item) => item.key);
    const diagram = layout(HANDOVER_SCREEN, ...keys);

    expect(diagram.steps).toEqual([]);
    expect(diagram.hidden.map((item) => item.texts[0]?.text)).toEqual([
      "8 bước đang ẩn",
      "7 bước đang ẩn",
      "9 bước đang ẩn",
    ]);
  });
});

describe("Name of a timer", () => {
  it.each(["a", "d"])(
    "given a long step number at the lifeline %s, then the name stays whole inside the diagram",
    (at) => {
      const diagram = layout({
        ...STEP_KINDS_SCREEN,
        steps: [
          {
            id: "s12a",
            kind: "timer",
            at,
            label: { vi: "Timer" },
            timer: "T3512",
            event: "start",
          },
        ],
      });

      const texts = diagram.steps[0]?.texts ?? [];
      expect(texts.map((item) => item.text)).toEqual([
        "12a",
        "T3512",
        "bắt đầu",
      ]);
      for (const { x, width } of texts) {
        expect(x + width).toBeLessThanOrEqual(diagram.width);
      }
    },
  );
});

describe("Name of a state", () => {
  it.each(["5g/2a", "5g/10a", "4g/2a"])(
    "given %s, then no word of a state is cut",
    async (variant) => {
      const { screens } = await readRealVariant(variant);
      for (const screen of screens) {
        for (const { step, texts } of layoutDiagram(makeDiagramInput(screen))
          .steps) {
          if (step.kind !== "state") continue;
          const words = describeUEState(step.set).split(/[\s-]+/);
          const drawn = texts.flatMap(({ text }) => text.split(/[\s-]+/));
          expect(drawn).toEqual(expect.arrayContaining(words));
        }
      }
    },
  );
});

describe("wrapText", () => {
  it("given a word with a sign, then the cut comes after the sign", () => {
    expect(
      wrapText("CM-CONNECTED, RRC_IDLE", "box", 95, estimateTextWidth, true),
    ).toEqual(["CM-", "CONNECTED,", "RRC_IDLE"]);
  });

  it("given a long word, then it is cut only when that is allowed", () => {
    const word = "Nsmf_PDUSession_CreateSMContext";
    const wrap = (canCutWords: boolean) =>
      wrapText(word, "box", 80, estimateTextWidth, canCutWords);

    expect(wrap(false)).toEqual([word]);
    expect(wrap(true).length).toBeGreaterThan(1);
    expect(wrap(true).join("")).toBe(word);
    for (const line of wrap(true)) {
      expect(estimateTextWidth(line, "box")).toBeLessThanOrEqual(80);
    }
  });
});
