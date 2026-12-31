type Cells = readonly [number, number, number, number];
type Corner = readonly [number, number];

/** Areas next to each other have one empty cell between them. */
const MARGIN = 0.5;

/**
 * Return the lines around a group of areas, as closed rings of corners in
 * cells. Neighbors share one ring, for example TA1 and TA2 of the story.
 */
export function outlineAreas(areas: readonly Cells[]): Corner[][] {
  const wide = areas.map(([left, top, right, bottom]) => ({
    left: left - MARGIN,
    top: top - MARGIN,
    right: right + MARGIN,
    bottom: bottom + MARGIN,
  }));
  const xs = listSteps(wide.flatMap(({ left, right }) => [left, right]));
  const ys = listSteps(wide.flatMap(({ top, bottom }) => [top, bottom]));
  const isInside = (x: number, y: number) =>
    wide.some(
      (box) => box.left <= x && x < box.right && box.top <= y && y < box.bottom,
    );

  // Each edge has the inside at its right, so the edges make rings.
  const edges: { from: Corner; to: Corner }[] = [];
  for (const [column, left] of xs.slice(0, -1).entries()) {
    for (const [row, top] of ys.slice(0, -1).entries()) {
      if (!isInside(left, top)) {
        continue;
      }
      const right = xs[column + 1] ?? left;
      const bottom = ys[row + 1] ?? top;
      if (!isInside(left, ys[row - 1] ?? -Infinity)) {
        edges.push({ from: [left, top], to: [right, top] });
      }
      if (!isInside(right, top)) {
        edges.push({ from: [right, top], to: [right, bottom] });
      }
      if (!isInside(left, bottom)) {
        edges.push({ from: [right, bottom], to: [left, bottom] });
      }
      if (!isInside(xs[column - 1] ?? -Infinity, top)) {
        edges.push({ from: [left, bottom], to: [left, top] });
      }
    }
  }
  const rings: Corner[][] = [];
  for (let edge = edges.shift(); edge; edge = edges.shift()) {
    const ring: Corner[] = [edge.from];
    let end = edge.to;
    for (;;) {
      const next = edges.findIndex(({ from }) => isSame(from, end));
      const [following] = next < 0 ? [] : edges.splice(next, 1);
      if (!following) {
        break;
      }
      ring.push(following.from);
      end = following.to;
    }
    rings.push(dropStraightCorners(ring));
  }
  return rings;
}

function listSteps(values: number[]): number[] {
  return [...new Set(values)].sort((left, right) => left - right);
}

function isSame(first: Corner, second: Corner): boolean {
  return first[0] === second[0] && first[1] === second[1];
}

function dropStraightCorners(ring: Corner[]): Corner[] {
  return ring.filter((corner, index) => {
    const before = ring.at(index - 1) ?? corner;
    const after = ring[(index + 1) % ring.length] ?? corner;
    return [0, 1].every(
      (axis) => before[axis] !== corner[axis] || corner[axis] !== after[axis],
    );
  });
}
