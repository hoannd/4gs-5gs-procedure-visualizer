import "./sequence-diagram.css";
import "./compare-diagram.css";

import { useEffect, useMemo, useRef } from "react";
import { Link, useSearchParams } from "react-router";

import { makeStepSearch } from "../popup/popup-link";
import {
  type ComparisonLayout,
  layoutComparison,
  type PairLine,
} from "../render/compare";
import type { DiagramInput, DiagramLayout } from "../render/diagram";
import { layoutDiagram } from "../render/layout-diagram";
import { listStepLifelines } from "../render/step";
import { type Translation, useTranslation } from "../ui/messages";
import {
  type Comparison,
  getGeneration,
  makeComparePath,
} from "./compare-view";
import { describePhase, makeDiagramTexts } from "./diagram-texts";
import { createTextMeasure } from "./measure-text";
import type { ScenarioView } from "./resolve-link";
import { computeMoments, describeBands } from "./screen-bands";
import { DiagramBody, DiagramHeader } from "./SequenceDiagram";
import { listDisplayedStates } from "./step-states";
import { describeStep } from "./step-text";
import { StepHint, useStepHint } from "./StepHint";
import { useDrag } from "./use-drag";
import { usePreload } from "./use-preload";
import { useZoom, type Zoom } from "./use-zoom";

/** The space between the two diagrams, for the lines of the pairs. */
const GUTTER_WIDTH = 72;
/** Space that stays between a chosen step and the names of the lifelines. */
const STEP_MARGIN = 8;

interface CompareDiagramProps {
  comparison: Comparison;
  /** On a narrow window, the only side that shows. */
  shownAlone: ScenarioView | null;
  collapsedPhases: ReadonlySet<string>;
  onPhaseToggle: (key: string) => void;
  selectedId: string | null;
  counterpartIds: string[];
  zoom: Zoom;
  onZoomChange: (zoom: Zoom) => void;
}

/** Two diagrams with common rows in one scroll box (figure E3-3). */
export function CompareDiagram(props: CompareDiagramProps) {
  const { comparison, shownAlone, collapsedPhases, selectedId } = props;
  const { left, right, pairs } = comparison;
  const translation = useTranslation();
  const frame = useRef<HTMLDivElement>(null);
  const phaseKeys = [...collapsedPhases].join(" ");

  const layout = useMemo((): ComparisonLayout => {
    const folded = new Set(phaseKeys.split(" "));
    const leftInput = makeInput(left, folded, translation);
    const rightInput = makeInput(right, folded, translation);
    return shownAlone
      ? {
          left: layoutDiagram(leftInput),
          right: layoutDiagram(rightInput),
          lines: [],
        }
      : layoutComparison(leftInput, rightInput, pairs);
  }, [left, right, pairs, phaseKeys, shownAlone, translation]);

  const all = [
    { view: left, layout: layout.left, x: 0 },
    {
      view: right,
      layout: layout.right,
      x: shownAlone ? 0 : layout.left.width + GUTTER_WIDTH,
    },
  ];
  const sides = shownAlone
    ? all.filter((side) => side.view === shownAlone)
    : all;
  const width = Math.max(...sides.map((side) => side.x + side.layout.width));
  const headerHeight = Math.max(
    ...sides.map((side) => side.layout.headerHeight),
  );
  const bodyHeight = Math.max(...sides.map((side) => side.layout.bodyHeight));
  const { scale, boxWidth, handleKey } = useZoom(
    frame,
    { width, height: headerHeight + bodyHeight },
    props.zoom,
    props.onZoomChange,
  );
  const drag = useDrag();
  const { hint, point, hide } = useStepHint(
    frame,
    {
      headerHeight,
      steps: sides.flatMap((side) =>
        side.layout.steps.map((item) => ({
          ...item,
          area: { ...item.area, x: item.area.x + side.x },
        })),
      ),
    },
    scale,
  );
  const hintView = sides.find(({ view }) =>
    view.screen.steps.some((step) => step.id === hint?.step.id),
  )?.view;

  // Another side, or a phase that opens, can bring the step into the diagram.
  const isSelectedShown = sides.some((side) =>
    side.layout.steps.some((item) => item.step.id === selectedId),
  );
  useEffect(() => {
    if (selectedId !== null) {
      frame.current
        ?.querySelector(`[data-step="${CSS.escape(selectedId)}"]`)
        ?.scrollIntoView({ block: "nearest", inline: "nearest" });
    }
  }, [selectedId, isSelectedShown, boxWidth]);

  return (
    <div
      ref={frame}
      className="diagram"
      role="group"
      tabIndex={0}
      aria-label={translation.messages.compareTitle}
      data-zoom={props.zoom}
      style={{ scrollPaddingTop: headerHeight * scale + STEP_MARGIN }}
      onKeyDown={handleKey}
      {...drag}
      onPointerDownCapture={hide}
      onPointerOver={point}
      onPointerLeave={hide}
    >
      <div
        className="compare-row compare-header"
        style={{ gap: GUTTER_WIDTH * scale }}
      >
        {sides.map((side) => (
          <DiagramHeader
            key={side.view.variant.variant}
            layout={hideGroupMarkers(side.layout)}
            scale={scale}
            highlighted={
              new Set(
                hint && hintView === side.view
                  ? listStepLifelines(hint.step)
                  : [],
              )
            }
          />
        ))}
      </div>
      <div
        className="compare-row"
        style={{ gap: GUTTER_WIDTH * scale, width: width * scale }}
      >
        {sides.map((side) => (
          <CompareSide
            key={side.view.variant.variant}
            view={side.view}
            layout={side.layout}
            scale={scale}
            selectedId={selectedId}
            counterpartIds={props.counterpartIds}
            onPhaseToggle={props.onPhaseToggle}
          />
        ))}
        {!shownAlone && (
          <PairLines
            lines={layout.lines}
            left={layout.left.width}
            height={bodyHeight}
            scale={scale}
            selectedId={selectedId}
          />
        )}
      </div>
      {hint && hintView && (
        <StepHint
          hint={hint}
          screen={hintView.screen}
          binding={hintView.bindings.get(hint.step.id)}
        />
      )}
    </div>
  );
}

/** Groups do not fold here, so their names do not look like buttons. */
function hideGroupMarkers(layout: DiagramLayout): DiagramLayout {
  return {
    ...layout,
    groups: layout.groups.map((group) => ({ ...group, marker: null })),
  };
}

function makeInput(
  view: ScenarioView,
  collapsedPhases: ReadonlySet<string>,
  translation: Translation,
): DiagramInput {
  const { variant, screen, scenarios, roles } = view;
  return {
    screen,
    hiddenLifelines: new Set(
      screen.lifelines.filter((item) => item.collapsed).map((item) => item.key),
    ),
    collapsedGroups: new Set(),
    collapsedPhases,
    bands: describeBands(
      computeMoments(variant, screen.key),
      scenarios.states,
      getGeneration(variant.variant),
      translation,
    ),
    roles,
    texts: makeDiagramTexts(translation),
    measureText: createTextMeasure(),
  };
}

interface CompareSideProps {
  view: ScenarioView;
  layout: DiagramLayout;
  scale: number;
  selectedId: string | null;
  counterpartIds: string[];
  onPhaseToggle: (key: string) => void;
}

function CompareSide(props: CompareSideProps) {
  const { view, layout, selectedId, counterpartIds } = props;
  const { variant, screen, bindings } = view;
  const translation = useTranslation();
  const [searchParams] = useSearchParams();
  const preload = usePreload(view);
  const describe = (step: Parameters<typeof describeStep>[0]) =>
    describeStep(step, screen, bindings.get(step.id), translation);
  return (
    <div data-side={getGeneration(variant.variant)} {...preload}>
      <DiagramBody
        layout={layout}
        scale={props.scale}
        bindings={view.pack && bindings}
        displayedStates={listDisplayedStates(
          variant,
          screen.key,
          view.scenarios.states,
          getGeneration(variant.variant),
        )}
        selectedStepId={selectedId}
        counterpartIds={counterpartIds}
        describePhase={(phase) => describePhase(phase, screen, translation)}
        onPhaseToggle={props.onPhaseToggle}
        describeStep={describe}
        renderLink={(step, content) => (
          <Link
            to={{
              // A narrow window then opens the side of this step.
              pathname: makeComparePath(variant.variant),
              ...makeStepSearch(searchParams, step.id),
            }}
            aria-label={describe(step)}
            aria-current={step.id === selectedId ? "step" : undefined}
          >
            {content}
          </Link>
        )}
      />
    </div>
  );
}

interface PairLinesProps {
  lines: PairLine[];
  /** Where the space between the diagrams starts. */
  left: number;
  height: number;
  scale: number;
  selectedId: string | null;
}

/** A screen reader gets the same from the button of the chosen step. */
function PairLines(props: PairLinesProps) {
  const { lines, left, height, scale, selectedId } = props;
  return (
    <svg
      className="pair-lines"
      aria-hidden="true"
      style={{ left: left * scale }}
      width={GUTTER_WIDTH * scale}
      height={height * scale}
      viewBox={`0 0 ${String(GUTTER_WIDTH)} ${String(height)}`}
    >
      {lines.map((line) => (
        <line
          key={`${line.left} ${line.right}`}
          data-crossing={line.isCrossing || undefined}
          data-selected={
            line.left === selectedId || line.right === selectedId || undefined
          }
          x1={0}
          y1={line.leftY}
          x2={GUTTER_WIDTH}
          y2={line.rightY}
        />
      ))}
    </svg>
  );
}
