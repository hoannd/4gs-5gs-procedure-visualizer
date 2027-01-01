import type {
  IndexedVariant,
  PlannedVariant,
  StoryBranch,
  StoryFile,
} from "../schema/built-content-1.gen";
import type { CaseOfGeneration } from "./list-cases";

/** A variant that opens, or one that has no content yet. */
export type CaseRow = IndexedVariant | PlannedVariant;

export interface CaseRows {
  main: CaseRow[];
  /** Variants that leave the way of the story, such as RRC_INACTIVE. */
  branches: (Omit<StoryBranch, "variants"> & { rows: CaseRow[] })[];
}

export function isIndexed(row: CaseRow): row is IndexedVariant {
  return "screens" in row;
}

/**
 * Put the variants of a case in the order of E.2.4: the ones of the story, the
 * others by their letter, and the branches at the end.
 *
 * The story can play a variant of another case too, such as 5g/1b in case 11.
 */
export function listCaseRows(
  { number, variants }: CaseOfGeneration,
  generation: string,
  story: StoryFile | null,
  known: readonly IndexedVariant[],
): CaseRows {
  const played =
    story?.journey.find((stage) => stage.case === number && stage.variants)
      ?.variants?.[generation] ?? [];
  const prefix = `${generation}/${String(number)}`;
  const planned = (story?.planned ?? []).filter(
    ({ variant }) => variant.slice(0, -1) === prefix,
  );
  const others = [...variants, ...planned].sort((left, right) =>
    left.variant.localeCompare(right.variant),
  );
  const branches = (story?.branches ?? [])
    .map(({ variants: names, ...branch }) => ({
      ...branch,
      rows: others.filter(({ variant }) => names.includes(variant)),
    }))
    .filter(({ rows }) => rows.length > 0);
  const apart = new Set([
    ...played,
    ...branches.flatMap(({ rows }) => rows.map(({ variant }) => variant)),
  ]);
  return {
    main: [
      ...played.flatMap(
        (name) => known.find(({ variant }) => variant === name) ?? [],
      ),
      ...others.filter(({ variant }) => !apart.has(variant)),
    ],
    branches,
  };
}
