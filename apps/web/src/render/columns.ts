/**
 * The spaces of the grid. Space 0 is the left margin, space `i` is before
 * column `i`, and the last space is the right margin.
 */
export const MIN_SPACE = 160;
export const MIN_MARGIN = 84;

/** Spaces `first` to `last` together need at least `width` pixels. */
export interface WidthNeed {
  first: number;
  last: number;
  width: number;
}

/**
 * Find the width of each space (table E3-1). First the needs of one space
 * count. Then the wider ones, from short to long, share what still lacks.
 */
export function computeSpaces(
  columnCount: number,
  needs: readonly WidthNeed[],
): number[] {
  if (columnCount === 0) {
    return [2 * MIN_MARGIN];
  }
  const spaces: number[] = Array.from(
    { length: columnCount + 1 },
    (_, index) =>
      index === 0 || index === columnCount ? MIN_MARGIN : MIN_SPACE,
  );
  const sorted = needs.toSorted(
    (left, right) => left.last - left.first - (right.last - right.first),
  );
  for (const { first, last, width } of sorted) {
    const missing = width - sumSpaces(spaces, first, last);
    if (missing > 0) {
      const share = Math.ceil(missing / (last - first + 1));
      for (let index = first; index <= last; index += 1) {
        spaces[index] = (spaces[index] ?? 0) + share;
      }
    }
  }
  return spaces;
}

export function sumSpaces(
  spaces: readonly number[],
  first: number,
  last: number,
): number {
  return spaces.slice(first, last + 1).reduce((sum, item) => sum + item, 0);
}
