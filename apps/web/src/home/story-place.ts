import type {
  JourneyStage,
  ScenarioIndex,
  TopologyFile,
  UEState,
} from "../schema/built-content-1.gen";
import { findDisplayedState } from "../ui/ue-state";

/** Where the UE is on the map, and what the network knows about it. */
export interface UEPlace {
  /** The key of a node or of a point. */
  at: string;
  state: UEState;
  /** The areas where the UE is registered. Without a registration, none. */
  areas: string[];
  /** The station of the connection to the core, if there is one. */
  connectedAt: string | null;
}

/** One stage of the story in one generation (table E2-3). */
export interface StoryStage {
  /** The place in the journey, from 1. Both generations have the same. */
  number: number;
  case: number;
  note: JourneyStage["note"];
  /** The stage plays an earlier case again, to join two cases (D2-7). */
  isJoining: boolean;
  variants: string[];
  before: UEPlace;
  /** What the UE is for a moment, such as connected in case 5. */
  between: UEPlace[];
  after: UEPlace;
  /**
   * How the UE gets to its new place: along the way of the case, or without
   * a way, such as from outside the coverage in case 11.
   */
  motion: "none" | "way" | "jump";
}

/** Follow the journey, and return what each stage does to the UE. */
export function listStages(
  topology: TopologyFile,
  { story, variants, states }: ScenarioIndex,
): StoryStage[] {
  const { generation, hotspots, ue } = topology;
  const indexed = new Map(variants.map((item) => [item.variant, item]));
  const told = new Map<number, string[]>();
  const stages: StoryStage[] = [];
  let areas: string[] = ue.tai_list;
  let before = getStart(topology);
  for (const [index, stage] of (story?.journey ?? []).entries()) {
    const own = stage.variants?.[generation];
    if (stage.variants && !own) {
      continue;
    }
    const isJoining = own === undefined;
    const names = own ?? told.get(stage.case) ?? [];
    told.set(stage.case, names);
    const played = names.flatMap((name) => indexed.get(name) ?? []);
    // A joining stage plays at the place where the UE is.
    const hotspot = isJoining
      ? undefined
      : hotspots.find((item) => item.case === stage.case);
    const at = hotspot?.path?.at(-1) ?? hotspot?.at ?? before.at;
    const oldAreas = areas;
    areas = hotspot?.tai_list ?? areas;
    const after = describePlace(
      at,
      played.at(-1)?.after ?? before.state,
      areas,
    );
    const ends = [before, after].map(({ state }) =>
      findDisplayedState(state, states, generation),
    );
    stages.push({
      number: index + 1,
      case: stage.case,
      note: stage.note,
      isJoining,
      variants: names,
      before,
      between: played
        .flatMap((item) => item.states_between ?? [])
        .filter((state) => {
          const displayed = findDisplayedState(state, states, generation);
          return displayed !== undefined && !ends.includes(displayed);
        })
        .map((state) => describePlace(at, state, oldAreas)),
      after,
      motion: at === before.at ? "none" : hotspot?.path ? "way" : "jump",
    });
    before = after;
  }
  return stages;
}

/** The place of the UE before the story. */
export function getStart({ ue }: TopologyFile): UEPlace {
  return describePlace(ue.start.at, ue.start.state, ue.tai_list);
}

function describePlace(at: string, state: UEState, areas: string[]): UEPlace {
  const isRegistered =
    state.emm === "EMM-REGISTERED" || state.rm === "RM-REGISTERED";
  const isConnected =
    state.ecm === "ECM-CONNECTED" || state.cm === "CM-CONNECTED";
  return {
    at,
    state,
    areas: isRegistered ? areas : [],
    connectedAt: isConnected ? at : null,
  };
}
