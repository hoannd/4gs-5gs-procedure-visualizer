import { useQuery } from "@tanstack/react-query";
import { useEffect, useMemo, useRef, useState } from "react";
import { Link, NavLink, useNavigate, useSearchParams } from "react-router";

import { usePublication } from "../data/publication";
import { makeStepSearch } from "../popup/popup-link";
import { isSelectable } from "../render/step";
import type { IndexedPack } from "../schema/evidence-pack-1.gen";
import { useTranslation } from "../ui/messages";
import { parseOutcome } from "../ui/outcome";
import type { Generation } from "../ui/preferences";
import { Problem } from "../ui/Problem";
import { UEStateBadge } from "../ui/UEStateBadge";
import {
  describeGeneration,
  makeComparePath,
  makeStepKey,
} from "./compare-view";
import { DiagramExport } from "./DiagramExport";
import { DiagramToolbar, type ViewForm } from "./DiagramToolbar";
import { DiagramView } from "./DiagramView";
import { EvidenceSummary } from "./EvidenceSummary";
import { listHiddenLifelines } from "./layout-screen";
import { PackPicker } from "./PackPicker";
import {
  findVariant,
  type LinkNotice,
  resolveScenarioLink,
  type ScenarioLink,
  type ScenarioView,
} from "./resolve-link";
import {
  type CollapsedPhases,
  foldPhases,
  listCollapsedPhases,
  settlePhases,
} from "./phase-folding";
import { PrintCopy } from "./PrintCopy";
import { ScreenBands } from "./ScreenBands";
import type { StepFocus } from "./step-focus";
import {
  findNextFound,
  keepUsableFilters,
  listDimmedSteps,
  listFoundSteps,
  NO_FILTERS,
  type StepFilters,
} from "./step-search";
import { SpecReferenceText } from "./StepExplanation";
import { StepFinder } from "./StepFinder";
import { StepLayout } from "./StepLayout";
import { StepList } from "./StepList";
import { focusStep } from "./use-step-keys";
import type { Zoom } from "./use-zoom";

interface ScenarioPageProps {
  generation: Generation;
  variantId: string;
  screenKey: string;
}

/** How a person looks at a variant. It is not a part of the link (E.3.6). */
export interface ViewOptions {
  form: ViewForm;
  /** The lifelines that the person showed or hid. */
  visibility: Readonly<Record<string, boolean>>;
  zoom: Zoom;
  collapsedGroups: ReadonlySet<string>;
  collapsedPhases: CollapsedPhases;
  filters: StepFilters;
}

export const FIRST_OPTIONS: ViewOptions = {
  form: "diagram",
  visibility: {},
  zoom: 1,
  collapsedGroups: new Set(),
  collapsedPhases: {},
  filters: NO_FILTERS,
};

export function ScenarioPage(props: ScenarioPageProps) {
  const { messages } = useTranslation();
  const publication = usePublication();
  const [searchParams] = useSearchParams();
  // The options stay when the person goes to another screen of the variant.
  const [options, setOptions] = useState(FIRST_OPTIONS);
  const link: ScenarioLink = {
    variant: `${props.generation}/${props.variantId}`,
    screen: props.screenKey,
    pack: searchParams.get("pack"),
    rev: searchParams.get("rev"),
  };
  const { data: view } = useQuery({
    // A new publication can change the answer for the same link.
    queryKey: [
      "scenario-link",
      link,
      publication.scenarios.content_rev,
      publication.evidence.version,
    ],
    queryFn: () => resolveScenarioLink(link, publication),
    staleTime: Infinity,
    throwOnError: true,
    // The diagram and the popup stay while the bindings of another pack load.
    placeholderData: (previous) =>
      previous?.variant.variant === link.variant &&
      previous.screen.key === link.screen
        ? previous
        : undefined,
  });

  if (view === undefined) {
    return <p role="status">{messages.loading}</p>;
  }
  if (view === null) {
    return (
      <Problem title={messages.notFoundTitle}>
        <p>{messages.notFoundText}</p>
        <Link to={`/h/${props.generation}`}>{messages.backHome}</Link>
      </Problem>
    );
  }
  return (
    <Scenario
      view={view}
      generation={props.generation}
      stepId={searchParams.get("step")}
      options={options}
      onOptionsChange={setOptions}
    />
  );
}

interface ScenarioProps {
  view: ScenarioView;
  generation: Generation;
  stepId: string | null;
  options: ViewOptions;
  onOptionsChange: (options: ViewOptions) => void;
  /** The address of the variant. The key of a screen follows it. */
  path?: string;
}

/** One screen of a variant. Studio shows it too, below its own address. */
export function Scenario(props: ScenarioProps) {
  const { view, generation, stepId, options, onOptionsChange, path } = props;
  const { messages, pickText } = useTranslation();
  const { variant, screen, scenarios } = view;
  const { form, visibility, zoom, collapsedGroups } = options;
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const article = useRef<HTMLElement>(null);
  const searchField = useRef<HTMLInputElement>(null);
  const hiddenLifelines = useMemo(
    () => listHiddenLifelines(screen, visibility),
    [screen, visibility],
  );
  const selectedStep =
    screen.steps.find((item) => item.id === stepId && isSelectable(item)) ??
    null;
  const notices = [...view.notices];
  if (stepId !== null && selectedStep === null) {
    notices.push("step-gone");
  }
  const setZoom = (value: Zoom) => {
    onOptionsChange({ ...options, zoom: value });
  };

  const selectedId = selectedStep?.id ?? null;
  const settledPhases = settlePhases(
    screen,
    options.collapsedPhases,
    selectedId,
  );
  useEffect(() => {
    if (settledPhases !== options.collapsedPhases) {
      onOptionsChange({ ...options, collapsedPhases: settledPhases });
    }
  }, [settledPhases, options, onOptionsChange]);
  const collapsedPhases = useMemo(
    () => listCollapsedPhases(screen, options.collapsedPhases, selectedId),
    [screen, options.collapsedPhases, selectedId],
  );
  const setPhases = (keys: string[], isCollapsed: boolean) => {
    onOptionsChange({
      ...options,
      collapsedPhases: foldPhases(
        screen,
        options.collapsedPhases,
        selectedId,
        keys,
        isCollapsed,
      ),
    });
  };
  const togglePhase = (key: string) => {
    setPhases([key], !collapsedPhases.has(key));
  };
  const toggleGroup = (group: string) => {
    const groups = new Set(collapsedGroups);
    if (!groups.delete(group)) {
      groups.add(group);
    }
    onOptionsChange({ ...options, collapsedGroups: groups });
  };

  const filters = keepUsableFilters(
    options.filters,
    screen,
    view.pack !== null,
  );
  const found = listFoundSteps(screen, filters.query, pickText);
  const foundSteps = new Set(found);
  const dimmedSteps = listDimmedSteps(screen, filters, view.bindings);
  const goToFound = (isBackward: boolean) => {
    const id = findNextFound(screen, found, selectedId, isBackward);
    if (id !== undefined && id !== selectedId) {
      const focus: StepFocus = { focusedStepId: id, staysInSearch: true };
      void navigate(makeStepSearch(searchParams, id), {
        preventScrollReset: true,
        state: focus,
      });
    }
  };
  return (
    <article ref={article} className="scenario">
      <title>{`${variant.variant} ${pickText(variant.title)} · PSIM`}</title>
      <header>
        <p className="variant-key">{variant.variant}</p>
        <h1>{pickText(variant.title)}</h1>
        <p>{pickText(variant.summary)}</p>
        <dl className="facts">
          <dt>{messages.specReferences}</dt>
          {variant.spec_refs.map((reference) => (
            <dd key={`${reference.doc} ${reference.clause}`}>
              <SpecReferenceText reference={reference} />
            </dd>
          ))}
          <dt>{messages.before}</dt>
          <dd>
            <UEStateBadge
              state={variant.before}
              states={scenarios.states}
              generation={generation}
            />
          </dd>
          <dt>{messages.after}</dt>
          <dd>
            <UEStateBadge
              state={variant.after}
              states={scenarios.states}
              generation={generation}
            />
          </dd>
        </dl>
        {path === undefined && <CompareLink view={view} stepId={selectedId} />}
      </header>
      <Notices notices={notices} pack={view.pack} />
      <EvidenceSummary view={view} />
      {variant.screens.length > 1 && (
        <ScreenBar view={view} path={path ?? `/s/${variant.variant}`} />
      )}
      <h2>
        {messages.steps}: {pickText(screen.title)}
      </h2>
      <DiagramToolbar
        packPicker={<PackPicker view={view} />}
        form={form}
        onFormChange={(value) => {
          onOptionsChange({ ...options, form: value });
        }}
        zoom={zoom}
        onZoomChange={setZoom}
        lifelines={screen.lifelines}
        hiddenLifelines={hiddenLifelines}
        onVisibilityChange={(keys, isVisible) => {
          const changes = keys.map((key) => [key, isVisible] as const);
          onOptionsChange({
            ...options,
            visibility: { ...visibility, ...Object.fromEntries(changes) },
          });
        }}
        collapsedGroups={collapsedGroups}
        onGroupToggle={toggleGroup}
        onShowAll={() => {
          const all = screen.lifelines.map((item) => [item.key, true] as const);
          onOptionsChange({
            ...options,
            visibility: { ...visibility, ...Object.fromEntries(all) },
            collapsedGroups: new Set(),
          });
        }}
        phases={screen.phases}
        collapsedPhases={collapsedPhases}
        onPhasesFold={(isCollapsed) => {
          setPhases(
            screen.phases.map((phase) => phase.key),
            isCollapsed,
          );
        }}
      />
      <DiagramExport view={view} generation={generation} options={options} />
      <PrintCopy view={view} generation={generation} options={options} />
      <StepFinder
        screen={screen}
        filters={filters}
        onFiltersChange={(value) => {
          onOptionsChange({ ...options, filters: value });
        }}
        foundCount={found.length}
        hasPack={view.pack !== null}
        searchField={searchField}
        onFoundStep={goToFound}
        onLeave={() => {
          focusStep(article.current, selectedId);
        }}
      />
      <StepLayout
        view={view}
        selectedStep={selectedStep}
        onFormToggle={() => {
          onOptionsChange({
            ...options,
            form: form === "diagram" ? "list" : "diagram",
          });
        }}
        onPhaseToggle={togglePhase}
        onSearchOpen={() => {
          searchField.current?.focus();
        }}
      >
        {form === "diagram" ? (
          <DiagramView
            view={view}
            generation={generation}
            hiddenLifelines={hiddenLifelines}
            collapsedGroups={collapsedGroups}
            onGroupToggle={toggleGroup}
            collapsedPhases={collapsedPhases}
            onPhaseToggle={togglePhase}
            dimmedSteps={dimmedSteps}
            foundSteps={foundSteps}
            selectedStep={selectedStep}
            zoom={zoom}
            onZoomChange={setZoom}
          />
        ) : (
          <ScreenBands view={view} generation={generation}>
            <StepList
              screen={screen}
              bindings={view.bindings}
              selectedStep={selectedStep}
              dimmedSteps={dimmedSteps}
              foundSteps={foundSteps}
            />
          </ScreenBands>
        )}
      </StepLayout>
    </article>
  );
}

/** Only a variant with a counterpart has the comparison (E.3.7). */
function CompareLink(props: { view: ScenarioView; stepId: string | null }) {
  const { variant, screen, scenarios } = props.view;
  const { messages } = useTranslation();
  const { counterpart } = variant;
  if (
    counterpart === undefined ||
    findVariant(scenarios, counterpart) === undefined
  ) {
    return null;
  }
  return (
    <p>
      <Link
        to={{
          pathname: makeComparePath(variant.variant),
          ...makeStepSearch(
            new URLSearchParams(),
            props.stepId && makeStepKey(variant, screen, props.stepId),
          ),
        }}
      >
        {messages.compareWith.replace("{}", describeGeneration(counterpart))}
      </Link>
    </p>
  );
}

const NOTICE_MESSAGES = {
  "rev-gone": "noticeRevGone",
  "pack-gone": "noticePackGone",
  "pack-superseded": "noticePackSuperseded",
  "pack-raw": "noticePackRaw",
  "step-gone": "noticeStepGone",
} as const satisfies Record<LinkNotice, string>;

interface NoticesProps {
  notices: LinkNotice[];
  pack: IndexedPack | null;
}

function Notices({ notices, pack }: NoticesProps) {
  const { messages } = useTranslation();
  return (
    <div role="status">
      {pack && <OutcomeNotice outcome={pack.outcome} />}
      {notices.map((notice) => (
        <p key={notice} className="notice">
          {messages[NOTICE_MESSAGES[notice]]}
        </p>
      ))}
    </div>
  );
}

/** Tells that the procedure of the pack did not go well (E.3.4). */
function OutcomeNotice({ outcome }: { outcome: string }) {
  const { messages } = useTranslation();
  const { outcomeClass, reason } = parseOutcome(outcome);
  if (outcomeClass !== "failure" && outcomeClass !== "timeout") {
    return null;
  }
  return (
    <p className="notice" data-outcome={outcomeClass}>
      {messages[`endedBy${outcomeClass}`]}
      {reason !== "" && (
        <>
          {" "}
          {messages.outcomeReason}: <code>{reason}</code>
        </>
      )}
    </p>
  );
}

/** The screens of the variant in their order (E.3.5). */
function ScreenBar({ view, path }: { view: ScenarioView; path: string }) {
  const { messages, pickText } = useTranslation();
  const [searchParams] = useSearchParams();
  // A step belongs to one screen. The pack and the version stay.
  return (
    <nav className="screens" aria-label={messages.screens}>
      {view.variant.screens.map((item, index) => (
        <NavLink
          key={item.key}
          to={{
            pathname: `${path}/${item.key}`,
            ...makeStepSearch(searchParams, null),
          }}
        >
          {index + 1} {pickText(item.title)}
        </NavLink>
      ))}
    </nav>
  );
}
