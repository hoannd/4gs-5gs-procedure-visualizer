import { type KeyboardEvent, type ReactNode, useEffect, useRef } from "react";
import { Link } from "react-router";

import { listPackChoices } from "../data/pack-choice";
import { usePublication } from "../data/publication";
import type {
  IndexedVariant,
  TopologyFile,
} from "../schema/built-content-1.gen";
import type { IndexedPack } from "../schema/evidence-pack-1.gen";
import {
  type ContentText,
  type Messages,
  useTranslation,
} from "../ui/messages";
import { describeOutcome, parseOutcome } from "../ui/outcome";
import { UEStateBadge } from "../ui/UEStateBadge";
import { type CaseRow, type CaseRows, isIndexed } from "./case-rows";
import { listUsedLines } from "./map-layout";
import type { StoryStage, UEPlace } from "./story-place";

interface CasePanelProps {
  caseNumber: number;
  title: ContentText | undefined;
  story: ContentText | undefined;
  rows: CaseRows;
  stage: StoryStage | null;
  topology: TopologyFile | undefined;
  /** New for each time that the panel must take the focus. */
  focusKey: string | null;
  onClose: () => void;
}

/** What happens in a case, and its variants (E.2.4). */
export function CasePanel(props: CasePanelProps) {
  const { caseNumber, title, story, rows, stage, topology, focusKey } = props;
  const { messages, pickText } = useTranslation();
  const panel = useRef<HTMLElement>(null);

  useEffect(() => {
    if (focusKey !== null) {
      // The main variant of the story, or the panel when nothing opens.
      const target = listRowLinks(panel.current)[0] ?? panel.current;
      target?.focus({ preventScroll: true });
    }
  }, [focusKey]);

  return (
    <section
      ref={panel}
      className="case-panel"
      aria-labelledby="case-title"
      tabIndex={-1}
      onKeyDown={moveFocus}
    >
      <header>
        <h2 id="case-title">
          <span className="case-number">
            {messages.caseNumber} {caseNumber}
          </span>{" "}
          {title && pickText(title)}
        </h2>
        <button
          type="button"
          aria-label={messages.closeCase}
          onClick={props.onClose}
        >
          ✕
        </button>
      </header>
      {stage?.note && <p className="case-note">{pickText(stage.note)}</p>}
      {/* The words of a case tell its own place, not that of a joining stage. */}
      {!stage?.isJoining && story && <p>{pickText(story)}</p>}
      {stage && topology && <StageTable stage={stage} topology={topology} />}
      <h3>{messages.variants}</h3>
      {rows.main.length === 0 && <p className="muted">{messages.noVariants}</p>}
      <VariantRows
        rows={rows.main}
        storyVariants={stage?.variants ?? []}
        generation={topology?.generation}
      />
      {rows.branches.map((branch) => (
        <section key={branch.state} aria-label={pickText(branch.title)}>
          <h3>{pickText(branch.title)}</h3>
          <p className="muted">{pickText(branch.text)}</p>
          <VariantRows
            rows={branch.rows}
            storyVariants={[]}
            generation={topology?.generation}
          />
        </section>
      ))}
    </section>
  );
}

function listRowLinks(panel: HTMLElement | null): HTMLElement[] {
  return [...(panel?.querySelectorAll<HTMLElement>(".case-variants a") ?? [])];
}

/** The arrows go through the variants that open. */
function moveFocus(event: KeyboardEvent<HTMLElement>) {
  const step = { ArrowDown: 1, ArrowUp: -1 }[event.key];
  const links = listRowLinks(event.currentTarget);
  const index = links.findIndex((link) => link === document.activeElement);
  if (step === undefined || index < 0) {
    return;
  }
  event.preventDefault();
  links[index + step]?.focus();
}

interface StageTableProps {
  stage: StoryStage;
  topology: TopologyFile;
}

/** All that the map tells about the stage, in words (E.2.3). */
function StageTable({ stage, topology }: StageTableProps) {
  const { messages, pickText } = useTranslation();
  const { states } = usePublication().scenarios;
  const nameNode = (key: string) => {
    const node = topology.nodes.find((item) => item.key === key);
    return node && pickText(node.label);
  };
  const rows: { name: string; render: (place: UEPlace) => ReactNode }[] = [
    {
      name: messages.placeOfUE,
      render: ({ at }) => nameNode(at) ?? messages.outsideCoverage,
    },
    {
      name: messages.stateOfUE,
      render: ({ state }) => (
        <UEStateBadge
          state={state}
          states={states}
          generation={topology.generation}
        />
      ),
    },
    {
      name: messages.connectedTo,
      render: (place) => {
        const lines = listUsedLines(topology, place);
        return lines.length === 0
          ? messages.nothing
          : lines.map((line) => (
              <div key={line.to}>
                <span>
                  {`${nameNode(line.to) ?? line.to} (${line.interface})`}
                </span>
              </div>
            ));
      },
    },
    {
      name: messages.registeredAreas,
      render: ({ areas }) =>
        topology.areas
          .filter(({ key }) => areas.includes(key))
          .map(({ label }) => pickText(label))
          .join(", ") || messages.nothing,
    },
  ];
  return (
    <>
      <table className="case-change">
        <thead>
          <tr>
            <td />
            <th scope="col">{messages.before}</th>
            <th scope="col">{messages.after}</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(({ name, render }) => (
            <tr key={name}>
              <th scope="row">{name}</th>
              <td>{render(stage.before)}</td>
              <td>{render(stage.after)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {stage.between.map((place, index) => (
        <p key={index} className="case-between">
          {messages.forAMoment}{" "}
          <UEStateBadge
            state={place.state}
            states={states}
            generation={topology.generation}
          />
        </p>
      ))}
    </>
  );
}

interface VariantRowsProps {
  rows: CaseRow[];
  storyVariants: readonly string[];
  generation: TopologyFile["generation"] | undefined;
}

function VariantRows({ rows, storyVariants, generation }: VariantRowsProps) {
  const { messages, pickText } = useTranslation();
  return (
    <ul className="case-variants">
      {rows.map((row) => (
        <li key={row.variant} data-planned={!isIndexed(row) || undefined}>
          {isIndexed(row) ? (
            <Link to={`/s/${row.variant}/${row.screens[0] ?? ""}`}>
              <span className="variant-key">{row.variant}</span>{" "}
              {pickText(row.title)}
            </Link>
          ) : (
            <span>
              <span className="variant-key">{row.variant}</span>{" "}
              {pickText(row.title)}
            </span>
          )}
          {storyVariants.includes(row.variant) && (
            <>
              {" "}
              <span className="case-mark">{messages.storyVariant}</span>
            </>
          )}
          {isIndexed(row) ? (
            <VariantFacts
              variant={row}
              generation={
                generation ?? (row.variant.startsWith("4g/") ? "4g" : "5g")
              }
            />
          ) : (
            <span className="muted">{messages.plannedVariant}</span>
          )}
        </li>
      ))}
    </ul>
  );
}

interface VariantFactsProps {
  variant: IndexedVariant;
  generation: TopologyFile["generation"];
}

/** Table D2-5. */
function VariantFacts({ variant, generation }: VariantFactsProps) {
  const { messages, pickText } = useTranslation();
  const { evidence, scenarios } = usePublication();
  const { packs, defaultPackId } = listPackChoices(
    evidence.variants[variant.variant],
    null,
  );
  const pack = packs.find((item) => item.pack_id === defaultPackId);
  const count = variant.screens.length;
  return (
    <>
      <p>{pickText(variant.summary)}</p>
      <ul className="variant-facts">
        <li>
          {[variant.before, variant.after].map((state, index) => (
            <span key={index}>
              {index > 0 && <span aria-hidden="true"> → </span>}
              <span className="visually-hidden">
                {index > 0 ? messages.after : messages.before}:{" "}
              </span>
              <UEStateBadge
                state={state}
                states={scenarios.states}
                generation={generation}
              />
            </span>
          ))}
        </li>
        <li>
          {(count === 1 ? messages.oneScreen : messages.screenCount).replace(
            "{}",
            String(count),
          )}
        </li>
        <li>{pack ? describeCounts(pack, messages) : messages.noTraceYet}</li>
        {listOtherEnds(packs, messages).map((words) => (
          <li key={words} className="case-other-end">
            {messages.alsoEndedBy.replace("{}", words)}
          </li>
        ))}
      </ul>
    </>
  );
}

function describeCounts({ counts }: IndexedPack, messages: Messages): string {
  const total = Object.values(counts).reduce((sum, count) => sum + count, 0);
  const found = total - (counts.NO_PACKET ?? 0);
  return messages.traceCounts
    .replace("{found}", String(found))
    .replace("{total}", String(total));
}

/** The ends that are not a success, for a person who looks for one. */
function listOtherEnds(packs: IndexedPack[], messages: Messages): string[] {
  const names = packs
    .map(({ outcome }) => parseOutcome(outcome))
    .filter(({ outcomeClass }) => outcomeClass !== "success")
    .map(({ name }) => describeOutcome(name, messages));
  return [...new Set(names)];
}
