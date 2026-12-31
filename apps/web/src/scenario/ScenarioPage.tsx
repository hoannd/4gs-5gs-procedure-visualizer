import { useQuery } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { Link, NavLink, useSearchParams } from "react-router";

import { usePublication } from "../data/publication";
import { makeStepSearch } from "../popup/popup-link";
import { isSelectable } from "../render/step";
import { useTranslation } from "../ui/messages";
import type { Generation } from "../ui/preferences";
import { Problem } from "../ui/Problem";
import { UEStateBadge } from "../ui/UEStateBadge";
import { DiagramToolbar, type ViewForm } from "./DiagramToolbar";
import { DiagramView } from "./DiagramView";
import { EvidenceSummary } from "./EvidenceSummary";
import {
  type LinkNotice,
  resolveScenarioLink,
  type ScenarioLink,
  type ScenarioView,
} from "./resolve-link";
import { SpecReferenceText } from "./StepExplanation";
import { StepLayout } from "./StepLayout";
import { StepList } from "./StepList";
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
}

export const FIRST_OPTIONS: ViewOptions = {
  form: "diagram",
  visibility: {},
  zoom: 1,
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
  const { form, visibility, zoom } = options;
  const hiddenLifelines = useMemo(
    () =>
      new Set(
        screen.lifelines
          .filter((item) => !(visibility[item.key] ?? !item.collapsed))
          .map((item) => item.key),
      ),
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
  return (
    <article className="scenario">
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
      </header>
      <Notices notices={notices} />
      <EvidenceSummary view={view} />
      {variant.screens.length > 1 && (
        <ScreenBar view={view} path={path ?? `/s/${variant.variant}`} />
      )}
      <h2>
        {messages.steps}: {pickText(screen.title)}
      </h2>
      <DiagramToolbar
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
      >
        {form === "diagram" ? (
          <DiagramView
            view={view}
            generation={generation}
            hiddenLifelines={hiddenLifelines}
            selectedStep={selectedStep}
            zoom={zoom}
            onZoomChange={setZoom}
          />
        ) : (
          <StepList
            screen={screen}
            bindings={view.bindings}
            selectedStep={selectedStep}
          />
        )}
      </StepLayout>
    </article>
  );
}

const NOTICE_MESSAGES = {
  "rev-gone": "noticeRevGone",
  "pack-gone": "noticePackGone",
  "pack-superseded": "noticePackSuperseded",
  "pack-raw": "noticePackRaw",
  "step-gone": "noticeStepGone",
} as const satisfies Record<LinkNotice, string>;

function Notices({ notices }: { notices: LinkNotice[] }) {
  const { messages } = useTranslation();
  return (
    <div role="status">
      {notices.map((notice) => (
        <p key={notice} className="notice">
          {messages[NOTICE_MESSAGES[notice]]}
        </p>
      ))}
    </div>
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
