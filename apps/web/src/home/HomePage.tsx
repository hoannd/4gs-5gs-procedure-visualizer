import { useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router";

import { usePublication } from "../data/publication";
import type { TopologyFile } from "../schema/built-content-1.gen";
import { useTranslation } from "../ui/messages";
import { type Generation, usePreferences } from "../ui/preferences";
import { findDisplayedState } from "../ui/ue-state";
import { listCases } from "./list-cases";
import { MapLegend, MapStatus } from "./MapNotes";
import { StoryMap } from "./StoryMap";
import { findUEPlace } from "./story-place";

interface HomePageProps {
  generation: Generation;
}

/** The map of the story (E.2), and its cases as a list. */
export function HomePage({ generation }: HomePageProps) {
  const { messages, pickText } = useTranslation();
  const { scenarios } = usePublication();
  const [search] = useSearchParams();
  const cases = listCases(scenarios, generation);
  const topology = scenarios.topologies.find(
    (item) => item.generation === generation,
  );
  const asked = Number(search.get("case"));
  const selectedCase = cases.some(({ number }) => number === asked)
    ? asked
    : null;

  useEffect(() => {
    usePreferences.setState({ generation });
  }, [generation]);

  return (
    <>
      <title>{`${generation.toUpperCase()} · PSIM`}</title>
      <h1>{messages.homeTitle}</h1>
      {topology && (
        <MapSection topology={topology} selectedCase={selectedCase} />
      )}
      {cases.length === 0 && <p>{messages.noScenarios}</p>}
      <ol className="cases">
        {cases.map((item) => (
          <li
            key={item.number}
            aria-current={item.number === selectedCase || undefined}
          >
            <h2>
              <span className="case-number">
                {messages.caseNumber} {item.number}
              </span>{" "}
              {item.title && pickText(item.title)}
            </h2>
            {item.story && <p>{pickText(item.story)}</p>}
            {item.variants.length === 0 && (
              <p className="muted">{messages.noVariants}</p>
            )}
            <ul className="variants">
              {item.variants.map((variant) => (
                <li key={variant.variant}>
                  <Link
                    to={`/s/${variant.variant}/${variant.screens[0] ?? ""}`}
                  >
                    <span className="variant-key">{variant.variant}</span>
                    <span>{pickText(variant.title)}</span>
                  </Link>
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ol>
    </>
  );
}

interface MapSectionProps {
  topology: TopologyFile;
  selectedCase: number | null;
}

function MapSection({ topology, selectedCase }: MapSectionProps) {
  const { messages } = useTranslation();
  const { scenarios } = usePublication();
  const [showsHiddenNodes, setShowsHiddenNodes] = useState(false);
  const place = useMemo(
    () => findUEPlace(topology, scenarios, selectedCase),
    [topology, scenarios, selectedCase],
  );
  return (
    <>
      <StoryMap
        topology={topology}
        place={place}
        displayed={findDisplayedState(
          place.state,
          scenarios.states,
          topology.generation,
        )}
        selectedCase={selectedCase}
        showsHiddenNodes={showsHiddenNodes}
        renderLink={({ case: number, label }, content) => (
          <Link
            to={{ search: `?case=${String(number)}` }}
            preventScrollReset
            aria-label={`${messages.caseNumber} ${String(number)}: ${label.text}`}
            aria-current={number === selectedCase || undefined}
          >
            {content}
          </Link>
        )}
      />
      <MapStatus
        topology={topology}
        states={scenarios.states}
        place={place}
        caseNumber={selectedCase ?? 1}
      />
      <MapLegend
        topology={topology}
        states={scenarios.states}
        showsHiddenNodes={showsHiddenNodes}
        onHiddenNodesChange={setShowsHiddenNodes}
      />
    </>
  );
}
