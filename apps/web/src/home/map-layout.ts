import type {
  Hotspot,
  MapArea,
  MapLink,
  MapNode,
  TopologyFile,
} from "../schema/built-content-1.gen";
import type { ContentText } from "../ui/messages";
import { outlineAreas } from "./area-outline";
import type { UEPlace } from "./story-place";

/** Pixels of one cell of the grid, before the map is fitted to the page. */
export const CELL = 20;
export const NODE = { width: 58, height: 30 };
export const BADGE_RADIUS = 12;
const LIST_ROW = 30;
/** Half the distance between two ways that go in opposite directions. */
const WAY_OFFSET = 14;
const ARROW = { length: 10, halfWidth: 5 };
const UE_HEIGHT = 22;

export interface Point {
  x: number;
  y: number;
}

export interface Label extends Point {
  text: string;
  anchor: "start" | "middle" | "end";
}

export interface Box extends Point {
  width: number;
  height: number;
}

export interface AreaLayout {
  key: string;
  kind: "city" | "shared" | "tracking";
  box: Box;
  label: Label;
}

export interface LineLayout {
  key: string;
  interface: string;
  path: string;
  /** Whether the UE uses this line now. */
  isActive: boolean;
  /** One end is a station. These lines are many, so they are pale. */
  isOfStation: boolean;
  /** The variants that use the line, when most of the story does not. */
  onlyFor: readonly string[] | null;
  label: Label | null;
}

export interface BusLayout {
  interface: string;
  path: string;
  stubs: string;
  label: Label;
}

export interface NodeLayout {
  key: string;
  label: string;
  isShared: boolean;
  isOptional: boolean;
  box: Box;
}

export interface HotspotLayout {
  case: number;
  /** The way of the UE. Without one, the UE stays at its station. */
  way: { path: string; arrow: string } | null;
  badge: Point;
  label: Label;
}

export interface MapLayout {
  width: number;
  height: number;
  areas: AreaLayout[];
  registered: { path: string; label: Label } | null;
  lines: LineLayout[];
  buses: BusLayout[];
  nodes: NodeLayout[];
  hotspots: HotspotLayout[];
  ue: { x: number; y: number; height: number; station: Point };
}

export interface MapInput {
  topology: TopologyFile;
  place: UEPlace;
  /** Whether the nodes that the map leaves out are visible, such as NRF. */
  showsHiddenNodes: boolean;
  pickText: (text: ContentText) => string;
  /** The words before the names of the areas of the UE. */
  registeredLabel: string;
}

/** Compute the place of everything on the map (E.2.1). Nothing is drawn. */
export function layoutMap(input: MapInput): MapLayout {
  const { topology, place, pickText } = input;
  const nodes = topology.nodes.filter(
    (node) => input.showsHiddenNodes || !node.hidden,
  );
  const places = new Map(
    [...topology.nodes, ...(topology.points ?? [])].map(({ key, at }) => [
      key,
      getCenter(at),
    ]),
  );
  const shown = new Set(nodes.map(({ key }) => key));
  const stations = listStations(topology);
  const lines = topology.links
    .filter(
      ({ hidden, from, to }) => !hidden && shown.has(from) && shown.has(to),
    )
    .map((link) => layoutLine(link, { places, stations, place }));
  const hotspots = layoutHotspots(topology.hotspots, places, shown, pickText);
  const bottoms = hotspots.map(({ badge }) => badge.y + LIST_ROW);
  return {
    width: topology.grid.cols * CELL,
    height: Math.max(topology.grid.rows * CELL, ...bottoms),
    areas: topology.areas.map((area) => layoutArea(area, pickText)),
    registered: layoutRegistered(input),
    lines,
    buses: (topology.buses ?? []).map(
      ({ interface: name, row, cols, nodes }) => {
        const left = getCenter([cols[0], row]);
        const right = getCenter([cols[1], row]);
        const members = nodes
          .filter((key) => shown.has(key))
          .map((key) => places.get(key) ?? left);
        return {
          interface: name,
          path: drawPath([left, right]),
          stubs: members
            .map((node) => drawPath([node, { x: node.x, y: left.y }]))
            .join(""),
          label: {
            text: name,
            x: left.x + (right.x - left.x) / 5,
            y: left.y - 8,
            anchor: "middle",
          },
        };
      },
    ),
    nodes: nodes.map((node) => layoutNode(node, topology.areas, pickText)),
    hotspots,
    ue: layoutUE(place, topology.hotspots, places),
  };
}

/** The places where the story puts the UE. */
function listStations({ hotspots }: TopologyFile): Set<string> {
  return new Set(
    hotspots.flatMap(({ at, path }) => [at ?? [], path ?? []].flat()),
  );
}

/** The lines of the station that serves the UE, from there to the core. */
export function listUsedLines(
  topology: TopologyFile,
  { connectedAt }: UEPlace,
): MapLink[] {
  return topology.links.filter(
    ({ hidden, from }) => !hidden && from === connectedAt,
  );
}

function getCenter([column, row]: readonly [number, number]): Point {
  return { x: (column + 0.5) * CELL, y: (row + 0.5) * CELL };
}

function drawPath(points: readonly Point[]): string {
  return points
    .map(({ x, y }, index) => `${index ? "L" : "M"}${String(x)} ${String(y)}`)
    .join("");
}

function layoutArea(
  { key, label, cells, parent, shared }: MapArea,
  pickText: MapInput["pickText"],
): AreaLayout {
  const [left, top, right, bottom] = cells;
  return {
    key,
    kind: shared ? "shared" : parent ? "tracking" : "city",
    box: {
      x: left * CELL,
      y: top * CELL,
      width: (right - left) * CELL,
      height: (bottom - top) * CELL,
    },
    label: {
      text: pickText(label),
      x: left * CELL + 8,
      y: top * CELL + 19,
      anchor: "start",
    },
  };
}

/** The TAI list of 4G, or the Registration Area of 5GS. */
function layoutRegistered(input: MapInput): MapLayout["registered"] {
  const { topology, place, pickText } = input;
  const areas = topology.areas.filter(({ key }) => place.areas.includes(key));
  const rings = outlineAreas(areas.map(({ cells }) => cells));
  const [corner] = rings[0] ?? [];
  if (!corner) {
    return null;
  }
  const names = areas.map(({ label }) => pickText(label)).join(", ");
  return {
    path: rings
      .map((ring) => ring.map(([x, y]) => ({ x: x * CELL, y: y * CELL })))
      .map((ring) => `${drawPath(ring)}Z`)
      .join(""),
    label: {
      text: `${input.registeredLabel}: ${names}`,
      x: corner[0] * CELL + 10,
      y: corner[1] * CELL + 4,
      anchor: "start",
    },
  };
}

function layoutNode(
  node: MapNode,
  areas: MapArea[],
  pickText: MapInput["pickText"],
): NodeLayout {
  const { x, y } = getCenter(node.at);
  return {
    key: node.key,
    label: pickText(node.label),
    isShared: areas.some(({ key, shared }) => key === node.area && shared),
    isOptional: node.hidden ?? false,
    box: { x: x - NODE.width / 2, y: y - NODE.height / 2, ...NODE },
  };
}

interface LineContext {
  places: ReadonlyMap<string, Point>;
  stations: ReadonlySet<string>;
  place: UEPlace;
}

function layoutLine(
  link: MapLink,
  { places, stations, place }: LineContext,
): LineLayout {
  const origin = { x: 0, y: 0 };
  const from = places.get(link.from) ?? origin;
  const to = places.get(link.to) ?? origin;
  const points = [from, ...(link.via ?? []).map(getCenter), to];
  const station = [link.from, link.to].find((key) => stations.has(key));
  const isActive = station !== undefined && station === place.connectedAt;
  return {
    key: `${link.from}-${link.to}-${link.interface}`,
    interface: link.interface,
    path: drawPath(points),
    isActive,
    isOfStation: station !== undefined,
    onlyFor: link.only_for ?? null,
    label:
      station === undefined
        ? labelLongestPart(link.interface, points)
        : // The lines of the stations are many, so only two have names.
          isActive
          ? labelNearCore(
              link.interface,
              ...(station === link.from
                ? ([to, from] as const)
                : ([from, to] as const)),
            )
          : null,
  };
}

function labelLongestPart(text: string, points: Point[]): Label {
  const parts = points
    .slice(1)
    .map((end, index) => ({ start: points[index] ?? end, end }));
  const getLength = ({ start, end }: (typeof parts)[number]) =>
    Math.hypot(end.x - start.x, end.y - start.y);
  const longest = parts.reduce((best, part) =>
    getLength(part) > getLength(best) ? part : best,
  );
  return {
    text,
    x: (longest.start.x + longest.end.x) / 2,
    y: (longest.start.y + longest.end.y) / 2 - 5,
    anchor: "middle",
  };
}

/** Near the core, because the lines of a station come together below. */
function labelNearCore(text: string, core: Point, station: Point): Label {
  return {
    text,
    x: core.x + (station.x - core.x) * 0.3,
    y: core.y + (station.y - core.y) * 0.3,
    anchor: "middle",
  };
}

function layoutHotspots(
  hotspots: readonly Hotspot[],
  places: ReadonlyMap<string, Point>,
  nodes: ReadonlySet<string>,
  pickText: MapInput["pickText"],
): HotspotLayout[] {
  const listed = new Map<string, number>();
  return hotspots.map((hotspot) => {
    const text = pickText(hotspot.label);
    if (hotspot.path) {
      const hasTwin = hotspots.some(
        ({ path }) => path?.join() === hotspot.path?.toReversed().join(),
      );
      const points = hotspot.path.flatMap((key) => places.get(key) ?? []);
      const isNode = nodes.has(hotspot.path.at(-1) ?? "");
      return {
        case: hotspot.case,
        ...layoutWay(points, { text, hasTwin, isNode }),
      };
    }
    // Cases at one station are a list below it (ADR-PSIM-088, MP-4).
    const station = hotspot.at ?? "";
    const row = listed.get(station) ?? 0;
    listed.set(station, row + 1);
    const { x, y } = places.get(station) ?? { x: 0, y: 0 };
    const badge = { x: x - 42, y: y + 2 * LIST_ROW + row * LIST_ROW };
    return {
      case: hotspot.case,
      way: null,
      badge,
      label: { text, x: badge.x + 20, y: badge.y + 4.5, anchor: "start" },
    };
  });
}

interface WayOptions {
  text: string;
  /** Another case goes the same way back. */
  hasTwin: boolean;
  /** The way ends at the edge of a node, not at a point. */
  isNode: boolean;
}

function layoutWay(
  points: Point[],
  { text, hasTwin, isNode }: WayOptions,
): Omit<HotspotLayout, "case"> {
  const [first = { x: 0, y: 0 }] = points;
  const last = points.at(-1) ?? first;
  const before = points.at(-2) ?? first;
  const length = Math.hypot(last.x - before.x, last.y - before.y) || 1;
  const direction = {
    x: (last.x - before.x) / length,
    y: (last.y - before.y) / length,
  };
  // Each of two opposite ways keeps to its right.
  const side = { x: -direction.y, y: direction.x };
  const shift = hasTwin ? WAY_OFFSET : 0;
  const moved = points.map(({ x, y }) => ({
    x: x + side.x * shift,
    y: y + side.y * shift,
  }));
  const end = moved.at(-1) ?? first;
  const gap = isNode ? getNodeEdge(direction) : 0;
  const tip = { x: end.x - direction.x * gap, y: end.y - direction.y * gap };
  const base = {
    x: tip.x - direction.x * ARROW.length,
    y: tip.y - direction.y * ARROW.length,
  };
  const corner = (sign: number) => ({
    x: base.x + side.x * ARROW.halfWidth * sign,
    y: base.y + side.y * ARROW.halfWidth * sign,
  });
  const start = moved.at(-2) ?? first;
  const badge = { x: (start.x + end.x) / 2, y: (start.y + end.y) / 2 };
  const isUpright = Math.abs(direction.y) > Math.abs(direction.x);
  const sign = side.x < 0 && hasTwin ? -1 : 1;
  return {
    way: {
      path: drawPath([...moved.slice(0, -1), base]),
      arrow: `${drawPath([tip, corner(1), corner(-1)])}Z`,
    },
    badge,
    label: isUpright
      ? {
          text,
          x: badge.x + 18 * sign,
          y: badge.y + 4.5,
          anchor: sign < 0 ? "end" : "start",
        }
      : { text, x: badge.x, y: badge.y + 30, anchor: "middle" },
  };
}

/** The distance from the center of a node to its edge. */
function getNodeEdge({ x, y }: Point): number {
  return Math.min(NODE.width / 2 / Math.abs(x), NODE.height / 2 / Math.abs(y));
}

/** The sign of the UE is above its station, or below if a way comes there. */
function layoutUE(
  place: UEPlace,
  hotspots: readonly Hotspot[],
  places: ReadonlyMap<string, Point>,
): MapLayout["ue"] {
  const station = places.get(place.at) ?? { x: 0, y: 0 };
  const isWayAbove = hotspots.some(
    ({ path }) =>
      path?.includes(place.at) &&
      path.some((key) => {
        const other = places.get(key) ?? station;
        return other.x === station.x && other.y < station.y;
      }),
  );
  const gap = NODE.height / 2 + 5;
  return {
    x: station.x - NODE.width / 2,
    y: isWayAbove ? station.y + gap : station.y - gap - UE_HEIGHT,
    height: UE_HEIGHT,
    station,
  };
}
