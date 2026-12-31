import { Link, useNavigate } from "react-router";

import { useTranslation } from "../ui/messages";
import type { CaseOfGeneration } from "./list-cases";
import type { HomeIntent } from "./home-intent";
import type { StoryStage } from "./story-place";
import {
  findNextStage,
  findPreviousStage,
  makeCaseSearch,
  makeStageSearch,
  type StoryPosition,
} from "./story-position";

interface StoryControlsProps {
  cases: CaseOfGeneration[];
  stages: StoryStage[];
  position: StoryPosition;
}

/** Back, next, and one mark for each case (E.2.3). */
export function StoryControls(props: StoryControlsProps) {
  const { cases, stages, position } = props;
  const { messages, pickText } = useTranslation();
  const navigate = useNavigate();
  const next = findNextStage(position, stages);
  const previous = findPreviousStage(position, stages);
  const go = (stage: StoryStage | undefined, intent: HomeIntent | null) => {
    if (stage) {
      void navigate(
        { search: makeStageSearch(stage) },
        { state: intent, preventScrollReset: true },
      );
    }
  };
  const isTold = (number: number) =>
    stages.some(
      (stage) =>
        stage.case === number &&
        !stage.isJoining &&
        stage.number <= position.lastNumber,
    );
  return (
    <nav className="story-controls" aria-label={messages.followStory}>
      {/* A button that is really disabled loses the focus at the end. */}
      <button
        type="button"
        aria-disabled={!previous}
        onClick={() => {
          go(previous, null);
        }}
      >
        {messages.storyBack}
      </button>
      <ol>
        {cases.map(({ number, title }) => (
          <li key={number}>
            <Link
              to={{ search: makeCaseSearch(number) }}
              state={{ home: "open" } satisfies HomeIntent}
              preventScrollReset
              data-told={isTold(number) || undefined}
              aria-current={number === position.caseNumber || undefined}
              aria-label={[
                `${messages.caseNumber} ${String(number)}`,
                ...(title ? [pickText(title)] : []),
              ].join(": ")}
            >
              {number}
            </Link>
          </li>
        ))}
      </ol>
      <button
        type="button"
        className="story-next"
        aria-disabled={!next}
        onClick={() => {
          go(next, { home: "play" });
        }}
      >
        {messages.storyNext}
      </button>
      <span className="muted">
        {messages.storyProgress
          .replace("{told}", String(position.lastNumber))
          .replace("{total}", String(stages.at(-1)?.number ?? 0))}
      </span>
    </nav>
  );
}
