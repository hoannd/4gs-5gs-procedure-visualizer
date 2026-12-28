import { useQuery } from "@tanstack/react-query";
import { Link, NavLink, useSearchParams } from "react-router";

import { usePublication } from "../data/publication";
import { useTranslation } from "../ui/messages";
import type { Generation } from "../ui/preferences";
import { Problem } from "../ui/Problem";
import { UEStateBadge } from "../ui/UEStateBadge";
import {
  type LinkNotice,
  resolveScenarioLink,
  type ScenarioLink,
  type ScenarioView,
} from "./resolve-link";
import { isSelectable } from "./step-text";
import { SpecReferenceText } from "./StepExplanation";
import { StepList } from "./StepList";

interface ScenarioPageProps {
  generation: Generation;
  variantId: string;
  screenKey: string;
}

export function ScenarioPage(props: ScenarioPageProps) {
  const { messages } = useTranslation();
  const publication = usePublication();
  const [searchParams] = useSearchParams();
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
    />
  );
}

interface ScenarioProps {
  view: ScenarioView;
  generation: Generation;
  stepId: string | null;
}

function Scenario({ view, generation, stepId }: ScenarioProps) {
  const { messages, pickText } = useTranslation();
  const { variant, screen, pack, scenarios } = view;
  const selectedStep =
    screen.steps.find((item) => item.id === stepId && isSelectable(item)) ??
    null;
  const notices = [...view.notices];
  if (stepId !== null && selectedStep === null) {
    notices.push("step-gone");
  }
  return (
    <article>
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
      <p className="evidence">
        {pack
          ? `${messages.evidence}: ${pack.label ?? pack.pack_id}`
          : messages.noEvidence}
      </p>
      {variant.screens.length > 1 && <ScreenBar view={view} />}
      <h2>
        {messages.steps}: {pickText(screen.title)}
      </h2>
      <StepList
        screen={screen}
        bindings={view.bindings}
        selectedStep={selectedStep}
      />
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
function ScreenBar({ view }: { view: ScenarioView }) {
  const { messages, pickText } = useTranslation();
  const [searchParams] = useSearchParams();
  // A step belongs to one screen. The pack and the version stay.
  const search = new URLSearchParams(searchParams);
  search.delete("step");
  return (
    <nav className="screens" aria-label={messages.screens}>
      {view.variant.screens.map((item, index) => (
        <NavLink
          key={item.key}
          to={{
            pathname: `/s/${view.variant.variant}/${item.key}`,
            search: search.toString(),
          }}
        >
          {index + 1} {pickText(item.title)}
        </NavLink>
      ))}
    </nav>
  );
}
