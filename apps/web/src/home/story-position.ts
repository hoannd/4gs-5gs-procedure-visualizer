import type { StoryStage, UEPlace } from "./story-place";

/** What the address of Home tells: the open case, and how far the story is. */
export interface StoryPosition {
  /** The case whose panel is open. */
  caseNumber: number | null;
  /** The stage that the panel tells about. */
  stage: StoryStage | null;
  /** Whether the stage is over. A case that was only opened is not. */
  isTold: boolean;
  /** The number of the last stage that is over, or 0. */
  lastNumber: number;
  place: UEPlace;
}

/**
 * Read `case` and `story` (table E1-2).
 *
 * `story` is the number of the last stage that was told. A case without it
 * was opened directly, so the UE is where it is before that case (E.2.3).
 */
export function readPosition(
  search: URLSearchParams,
  stages: readonly StoryStage[],
  cases: readonly number[],
  start: UEPlace,
): StoryPosition {
  const asked = Number(search.get("case"));
  const caseNumber = cases.includes(asked) ? asked : null;
  const told = stages.find(
    (stage) =>
      stage.number === Number(search.get("story")) &&
      (!search.has("case") || stage.case === caseNumber),
  );
  if (told) {
    return {
      caseNumber,
      stage: told,
      isTold: true,
      lastNumber: told.number,
      place: told.after,
    };
  }
  const index = stages.findIndex(
    (stage) => stage.case === caseNumber && !stage.isJoining,
  );
  const stage = stages[index] ?? null;
  return {
    caseNumber,
    stage,
    isTold: false,
    lastNumber: stages[index - 1]?.number ?? 0,
    place: stage?.before ?? start,
  };
}

/** The stage that the button "next" plays. */
export function findNextStage(
  { lastNumber }: StoryPosition,
  stages: readonly StoryStage[],
): StoryStage | undefined {
  return stages.find(({ number }) => number > lastNumber);
}

/** The stage that the button "back" shows. */
export function findPreviousStage(
  { lastNumber, isTold }: StoryPosition,
  stages: readonly StoryStage[],
): StoryStage | undefined {
  return stages.findLast(({ number }) =>
    isTold ? number < lastNumber : number <= lastNumber,
  );
}

export function makeCaseSearch(caseNumber: number): string {
  return `?case=${String(caseNumber)}`;
}

export function makeStageSearch({ case: number, number: story }: StoryStage) {
  return `${makeCaseSearch(number)}&story=${String(story)}`;
}
