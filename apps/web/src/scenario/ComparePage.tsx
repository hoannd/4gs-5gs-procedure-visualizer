import { useQuery } from "@tanstack/react-query";
import { type KeyboardEvent, useRef, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router";

import { usePublication } from "../data/publication";
import { makeStepSearch } from "../popup/popup-link";
import { getStepNumber, isSelectable, type Step } from "../render/step";
import { useTranslation } from "../ui/messages";
import type { Generation } from "../ui/preferences";
import { Problem } from "../ui/Problem";
import { NARROW_WINDOW, useMediaQuery } from "../ui/use-media-query";
import {
  type Comparison,
  describeGeneration,
  findSides,
  getGeneration,
  makeComparePath,
  readComparison,
} from "./compare-view";
import { CompareDiagram } from "./CompareDiagram";
import { ZoomButtons } from "./DiagramToolbar";
import { EvidenceSummary } from "./EvidenceSummary";
import {
  type CollapsedPhases,
  foldPhases,
  listCollapsedPhases,
} from "./phase-folding";
import type { ScenarioView } from "./resolve-link";
import { hasModifier, type StepFocus } from "./step-focus";
import { StepLayout } from "./StepLayout";
import type { Zoom } from "./use-zoom";

interface ComparePageProps {
  /** On a narrow window, the page shows the side of this variant. */
  generation: Generation;
  variantId: string;
}

/** 4G and 5GS of one situation, side by side (SAD-PSIM-001, E.3.7). */
export function ComparePage({ generation, variantId }: ComparePageProps) {
  const { messages } = useTranslation();
  const publication = usePublication();
  const variant = `${generation}/${variantId}`;
  const sides = findSides(publication.scenarios, variant);
  const { data: comparison } = useQuery({
    queryKey: [
      "comparison",
      sides?.left.variant,
      publication.scenarios.content_rev,
      publication.evidence.version,
    ],
    queryFn: () => (sides ? readComparison(sides, publication) : null),
    enabled: sides !== null,
    staleTime: Infinity,
    structuralSharing: false,
    throwOnError: true,
  });

  if (sides === null) {
    return (
      <Problem title={messages.notFoundTitle}>
        <p>{messages.compareNone}</p>
        <Link to={`/h/${generation}`}>{messages.backHome}</Link>
      </Problem>
    );
  }
  if (!comparison) {
    return <p role="status">{messages.loading}</p>;
  }
  return (
    <ComparedVariants
      key={sides.left.variant}
      comparison={comparison}
      generation={generation}
    />
  );
}

interface ComparedVariantsProps {
  comparison: Comparison;
  generation: Generation;
}

function ComparedVariants(props: ComparedVariantsProps) {
  const { comparison, generation } = props;
  const { left, right } = comparison;
  const { messages, pickText } = useTranslation();
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const isNarrow = useMediaQuery(NARROW_WINDOW);
  const content = useRef<HTMLDivElement>(null);
  const [zoom, setZoom] = useState<Zoom>("width");
  const [collapsed, setCollapsed] = useState<CollapsedPhases>({});

  const shown = generation === "4g" ? left : right;
  const stepId = searchParams.get("step");
  const selectedStep = findStep(left, stepId) ?? findStep(right, stepId);
  const selectedId = selectedStep?.id ?? null;
  const selectedView = findStep(right, selectedId) ? right : left;
  const counterparts = findCounterparts(comparison, selectedId);
  // The keys go through the side that has the focus, also before a choice.
  const [focused, setFocused] = useState<FocusedSide | null>(null);
  const keysView =
    focused?.selectedId === selectedId
      ? focused.view
      : selectedStep
        ? selectedView
        : shown;

  /** The same page with a step. A narrow window shows the side of the step. */
  const makeStepLink = (step: Step) => ({
    pathname: makeComparePath(
      (findStep(left, step.id) ? left : right).variant.variant,
    ),
    ...makeStepSearch(searchParams, step.id),
  });
  const listCollapsed = (view: ScenarioView) =>
    listCollapsedPhases(view.screen, collapsed, selectedId);
  const togglePhase = (key: string) => {
    const view = left.screen.phases.some((phase) => phase.key === key)
      ? left
      : right;
    setCollapsed(
      foldPhases(
        view.screen,
        collapsed,
        selectedId,
        [key],
        !listCollapsed(view).has(key),
      ),
    );
  };
  const handleKey = (event: KeyboardEvent) => {
    const from =
      event.target instanceof Element && content.current?.contains(event.target)
        ? event.target.closest<SVGElement>("[data-step]")?.dataset.step
        : undefined;
    const isToRight = event.key === "ArrowRight";
    const [target] = findCounterparts(comparison, from ?? null);
    if (
      event.defaultPrevented ||
      hasModifier(event) ||
      !(isToRight || event.key === "ArrowLeft") ||
      !target ||
      findStep(isToRight ? right : left, target.id) === null
    ) {
      return;
    }
    event.preventDefault();
    const focus: StepFocus = { focusedStepId: target.id };
    void navigate(makeStepLink(target), {
      preventScrollReset: true,
      state: focus,
    });
  };

  return (
    <article className="scenario comparison" onKeyDown={handleKey}>
      <title>{`${left.variant.variant} · ${right.variant.variant} · PSIM`}</title>
      <h1>{messages.compareTitle}</h1>
      {stepId !== null && selectedStep === null && (
        <p role="status" className="notice">
          {messages.noticeStepGone}
        </p>
      )}
      <div className="compare-sides">
        {(isNarrow ? [shown] : [left, right]).map((view) => (
          <section key={view.variant.variant}>
            <h2>
              {describeGeneration(view.variant.variant)}:{" "}
              {pickText(view.variant.title)}
            </h2>
            <EvidenceSummary view={view} />
            <ScenarioLink view={view} selectedId={selectedId} />
          </section>
        ))}
      </div>
      <div className="diagram-toolbar">
        {isNarrow && (
          <SideSwitch
            comparison={comparison}
            shown={shown}
            counterpart={counterparts[0]}
          />
        )}
        <ZoomButtons zoom={zoom} onZoomChange={setZoom} />
        <details>
          <summary>{messages.shortcuts}</summary>
          <p>{messages.compareKeys}</p>
        </details>
      </div>
      {!isNarrow && <p className="muted">{messages.compareHint}</p>}
      <StepLayout
        view={selectedView}
        keysView={keysView}
        selectedStep={selectedStep}
        // The key is the place in the list: after a click, the same element
        // leads back, so the focus stays in the popup.
        stepAction={counterparts.map((step, index) => (
          <Link key={index} to={makeStepLink(step)}>
            {messages.counterpartStep
              .replace("{}", describeGeneration(step.id))
              .replace("{}", getStepNumber(step))}
          </Link>
        ))}
        onFormToggle={doNothing}
        onPhaseToggle={togglePhase}
        onSearchOpen={doNothing}
      >
        <div
          ref={content}
          onFocus={(event) => {
            const id =
              event.target.closest<SVGElement>("[data-step], [data-phase]")
                ?.dataset ?? {};
            const key = id.step ?? id.phase;
            if (key !== undefined) {
              setFocused({
                view: key.startsWith(`${left.screen.key}/`) ? left : right,
                selectedId,
              });
            }
          }}
        >
          <CompareDiagram
            comparison={comparison}
            shownAlone={isNarrow ? shown : null}
            collapsedPhases={
              new Set([...listCollapsed(left), ...listCollapsed(right)])
            }
            onPhaseToggle={togglePhase}
            selectedId={selectedId}
            counterpartIds={counterparts.map((step) => step.id)}
            zoom={zoom}
            onZoomChange={setZoom}
          />
        </div>
      </StepLayout>
    </article>
  );
}

interface FocusedSide {
  view: ScenarioView;
  /** The chosen step at that moment. After another choice, this is old. */
  selectedId: string | null;
}

/** The comparison has no list and no search. */
function doNothing() {
  return undefined;
}

function findStep(view: ScenarioView, stepId: string | null): Step | null {
  return (
    view.screen.steps.find(
      (item) => item.id === stepId && isSelectable(item),
    ) ?? null
  );
}

/** The steps of the other side that belong to a step. */
function findCounterparts(
  { left, right, pairs }: Comparison,
  stepId: string | null,
): Step[] {
  return pairs
    .flatMap((pair) =>
      pair.left === stepId
        ? [findStep(right, pair.right)]
        : pair.right === stepId
          ? [findStep(left, pair.left)]
          : [],
    )
    .filter((step) => step !== null);
}

/** The way back to one diagram, which has all tools. */
function ScenarioLink(props: {
  view: ScenarioView;
  selectedId: string | null;
}) {
  const { view, selectedId } = props;
  const { messages } = useTranslation();
  const { variant } = view.variant;
  const firstKey =
    findStep(view, selectedId)?.id ?? view.screen.steps[0]?.id ?? "";
  const [screenKey = "", stepId = ""] = firstKey
    .slice(variant.length + 1)
    .split("/");
  return (
    <Link
      to={{
        pathname: `/s/${variant}/${screenKey}`,
        search: firstKey === selectedId ? `step=${stepId}` : "",
      }}
    >
      {messages.openDiagram}
    </Link>
  );
}

interface SideSwitchProps {
  comparison: Comparison;
  shown: ScenarioView;
  /** The step of the other side that belongs to the chosen one. */
  counterpart: Step | undefined;
}

/** A narrow window shows one side. The chosen step stays (E.3.7). */
function SideSwitch({ comparison, shown, counterpart }: SideSwitchProps) {
  const { messages } = useTranslation();
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  return (
    <div role="group" aria-label={messages.sides}>
      {[comparison.left, comparison.right].map((view) => (
        <button
          key={view.variant.variant}
          type="button"
          aria-pressed={view === shown}
          onClick={() => {
            if (view !== shown) {
              void navigate(
                {
                  pathname: makeComparePath(view.variant.variant),
                  ...makeStepSearch(
                    searchParams,
                    counterpart?.id ?? searchParams.get("step"),
                  ),
                },
                { replace: true, preventScrollReset: true },
              );
            }
          }}
        >
          {getGeneration(view.variant.variant) === "4g" ? "4G" : "5GS"}
        </button>
      ))}
    </div>
  );
}
