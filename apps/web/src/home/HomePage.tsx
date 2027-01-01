import {
  type KeyboardEvent,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { Link, useNavigate, useSearchParams } from "react-router";

import { usePublication } from "../data/publication";
import type { TopologyFile } from "../schema/built-content-1.gen";
import { useTranslation } from "../ui/messages";
import { type Generation, usePreferences } from "../ui/preferences";
import { findDisplayedState } from "../ui/ue-state";
import { listCaseRows } from "./case-rows";
import { CasePanel } from "./CasePanel";
import { type HomeIntent, useHomeIntent } from "./home-intent";
import { type CaseOfGeneration, listCases } from "./list-cases";
import { MapLegend, MapStatus } from "./MapNotes";
import { useStoryPlay } from "./story-play";
import { getStart, listStages, type StoryStage } from "./story-place";
import {
  makeCaseSearch,
  readPosition,
  type StoryPosition,
} from "./story-position";
import { StoryControls } from "./StoryControls";
import { StoryMap } from "./StoryMap";
import "./home-page.css";

interface HomePageProps {
  generation: Generation;
}

/** The map of the story, and the panel of one case (E.2). */
export function HomePage({ generation }: HomePageProps) {
  const { messages } = useTranslation();
  const { scenarios } = usePublication();
  const [search] = useSearchParams();
  const navigate = useNavigate();
  const page = useRef<HTMLDivElement>(null);
  const focusKey = useHomeIntent("open");
  const cases = listCases(scenarios, generation);
  const topology = scenarios.topologies.find(
    (item) => item.generation === generation,
  );
  const stages = useMemo(
    () => (topology ? listStages(topology, scenarios) : []),
    [topology, scenarios],
  );
  const position = readPosition(
    search,
    stages,
    cases.map(({ number }) => number),
    topology ? getStart(topology) : NOWHERE,
  );
  const { caseNumber, stage, isTold } = position;
  const openCase = cases.find(({ number }) => number === caseNumber);

  useEffect(() => {
    usePreferences.setState({ generation });
  }, [generation]);

  const closeCase = () => {
    // The UE stays where the story has put it.
    const kept = isTold && stage ? `?story=${String(stage.number)}` : "";
    void navigate({ search: kept }, { preventScrollReset: true });
    page.current
      ?.querySelector<HTMLElement>(
        `.map-hotspot[data-case="${String(caseNumber)}"] a`,
      )
      ?.focus({ preventScroll: true });
  };

  return (
    <div
      ref={page}
      className="home"
      onKeyDown={(event: KeyboardEvent) => {
        if (event.key === "Escape" && openCase) {
          closeCase();
        }
      }}
    >
      <title>{`${generation.toUpperCase()} · PSIM`}</title>
      <h1>{messages.homeTitle}</h1>
      {topology && (
        <MapSection
          topology={topology}
          cases={cases}
          stages={stages}
          position={position}
        />
      )}
      {openCase ? (
        <CasePanel
          caseNumber={openCase.number}
          title={openCase.title}
          story={openCase.story}
          rows={listCaseRows(
            openCase,
            generation,
            scenarios.story,
            scenarios.variants,
          )}
          stage={stage}
          topology={topology}
          focusKey={focusKey}
          onClose={closeCase}
        />
      ) : (
        <CaseList cases={cases} />
      )}
    </div>
  );
}

/** Content without a map has no place for the UE, and nothing shows one. */
const NOWHERE = { at: "", state: {}, areas: [], connectedAt: null };

function CaseList({ cases }: { cases: CaseOfGeneration[] }) {
  const { messages, pickText } = useTranslation();
  if (cases.length === 0) {
    return <p>{messages.noScenarios}</p>;
  }
  return (
    <nav className="case-list" aria-label={messages.chooseCase}>
      <h2>{messages.chooseCase}</h2>
      <ol>
        {cases.map(({ number, title }) => (
          <li key={number}>
            <Link
              to={{ search: makeCaseSearch(number) }}
              state={{ home: "open" } satisfies HomeIntent}
              preventScrollReset
            >
              <span className="case-number">
                {messages.caseNumber} {number}
              </span>{" "}
              {title && pickText(title)}
            </Link>
          </li>
        ))}
      </ol>
    </nav>
  );
}

interface MapSectionProps {
  topology: TopologyFile;
  cases: CaseOfGeneration[];
  stages: StoryStage[];
  position: StoryPosition;
}

function MapSection(props: MapSectionProps) {
  const { topology, cases, stages, position } = props;
  const { messages } = useTranslation();
  const { states } = usePublication().scenarios;
  const [showsHiddenNodes, setShowsHiddenNodes] = useState(false);
  const { stage, caseNumber, isTold } = position;
  const playKey = useHomeIntent("play");
  const { place, isPlaying } = useStoryPlay(
    isTold ? stage : null,
    playKey,
    position.place,
  );
  // A joining stage is not at the hotspot of the case that it repeats.
  const selectedCase = stage?.isJoining ? null : caseNumber;
  return (
    <div className="home-map">
      <StoryMap
        topology={topology}
        place={place}
        displayed={findDisplayedState(place.state, states, topology.generation)}
        selectedCase={selectedCase}
        showsHiddenNodes={showsHiddenNodes}
        playedStage={isPlaying ? stage : null}
        renderLink={({ case: number, label }, content) => (
          <Link
            to={{ search: makeCaseSearch(number) }}
            state={{ home: "open" } satisfies HomeIntent}
            preventScrollReset
            aria-label={`${messages.caseNumber} ${String(number)}: ${label.text}`}
            aria-current={number === selectedCase || undefined}
          >
            {content}
          </Link>
        )}
      />
      {stages.length > 0 && (
        <StoryControls cases={cases} stages={stages} position={position} />
      )}
      <MapStatus
        topology={topology}
        states={states}
        place={position.place}
        time={(isTold ? messages.ueAfterCase : messages.ueBeforeCase).replace(
          "{}",
          String(stage?.case ?? stages[0]?.case ?? 1),
        )}
      />
      <MapLegend
        topology={topology}
        states={states}
        showsHiddenNodes={showsHiddenNodes}
        onHiddenNodesChange={setShowsHiddenNodes}
      />
    </div>
  );
}
