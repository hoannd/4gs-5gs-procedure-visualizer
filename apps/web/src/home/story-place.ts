import type {
  ScenarioIndex,
  TopologyFile,
  UEState,
} from "../schema/built-content-1.gen";

/** Where the UE is on the map, and what the network knows about it. */
export interface UEPlace {
  /** The key of a node or of a point. */
  at: string;
  state: UEState;
  /** The areas where the UE is registered. Without a registration, none. */
  areas: string[];
  /** Whether the UE has a connection to the core. */
  isConnected: boolean;
}

/**
 * Follow the journey up to a case, and return the place of the UE before it.
 * Without a case, or with one that the generation does not have, the UE is at
 * the start of the story.
 */
export function findUEPlace(
  topology: TopologyFile,
  { story, variants }: ScenarioIndex,
  caseNumber: number | null,
): UEPlace {
  const { generation, hotspots, ue } = topology;
  const statesAfter = new Map(
    variants.map((item) => [item.variant, item.after]),
  );
  const start = describePlace(ue.start.at, ue.start.state, ue.tai_list);
  if (caseNumber === null) {
    return start;
  }
  let { at, state }: { at: string; state: UEState } = ue.start;
  let areas: string[] = ue.tai_list;
  const told = new Map<number, UEState>();
  for (const stage of story?.journey ?? []) {
    const last = stage.variants?.[generation]?.at(-1);
    if (last === undefined) {
      // This stage plays its case again, at the place where the UE is.
      state = (stage.variants ? undefined : told.get(stage.case)) ?? state;
      continue;
    }
    if (stage.case === caseNumber) {
      return describePlace(at, state, areas);
    }
    const hotspot = hotspots.find((item) => item.case === stage.case);
    at = hotspot?.path?.at(-1) ?? hotspot?.at ?? at;
    areas = hotspot?.tai_list ?? areas;
    state = statesAfter.get(last) ?? state;
    told.set(stage.case, state);
  }
  return start;
}

function describePlace(at: string, state: UEState, areas: string[]): UEPlace {
  const isRegistered =
    state.emm === "EMM-REGISTERED" || state.rm === "RM-REGISTERED";
  return {
    at,
    state,
    areas: isRegistered ? areas : [],
    isConnected: state.ecm === "ECM-CONNECTED" || state.cm === "CM-CONNECTED",
  };
}
