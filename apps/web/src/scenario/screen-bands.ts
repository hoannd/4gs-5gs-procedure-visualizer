import type { Band } from "../render/diagram";
import type {
  BuiltVariant,
  StatesFile,
  TunnelState,
  UEState,
} from "../schema/built-content-1.gen";
import type { Translation } from "../ui/messages";
import type { Generation } from "../ui/preferences";
import { findDisplayedState } from "../ui/ue-state";

type Ends = readonly [string, string];

/** The state of the UE and of each tunnel at one moment. */
export interface Moment {
  state: UEState;
  tunnels: { name: string; state: TunnelState; between: Ends | null }[];
}

export interface ScreenMoments {
  enter: Moment;
  leave: Moment;
  isFirst: boolean;
  isLast: boolean;
}

/**
 * The states when a person enters and leaves a screen (figure E3-2). They
 * start at `before`, and each step of kind `state` or `tunnel` changes them.
 */
export function computeMoments(
  variant: BuiltVariant,
  screenKey: string,
): ScreenMoments {
  const names = [
    ...new Set([
      ...Object.keys(variant.tunnels?.before ?? {}),
      ...Object.keys(variant.tunnels?.after ?? {}),
    ]),
  ];
  let state = variant.before;
  const tunnels = new Map(
    names.map((name) => [
      name,
      {
        name,
        state: variant.tunnels?.before?.[name] ?? "none",
        between: findFirstEnds(variant, name),
      },
    ]),
  );
  const takeMoment = (): Moment => ({ state, tunnels: [...tunnels.values()] });

  let enter = takeMoment();
  for (const screen of variant.screens) {
    if (screen.key === screenKey) {
      enter = takeMoment();
    }
    for (const step of screen.steps) {
      if (step.kind === "state") {
        state = { ...state, ...step.set };
      } else if (step.kind === "tunnel") {
        const last = tunnels.get(step.name)?.state ?? "none";
        tunnels.set(step.name, {
          name: step.name,
          // A tunnel that changes keeps its state.
          state: step.event === "modified" ? last : step.event,
          between: step.between,
        });
      }
    }
    if (screen.key === screenKey) {
      break;
    }
  }
  return {
    enter,
    leave: takeMoment(),
    isFirst: variant.screens[0]?.key === screenKey,
    isLast: variant.screens.at(-1)?.key === screenKey,
  };
}

/**
 * The ends of a tunnel that exists before the variant. Only a step names
 * them. A step that modifies a tunnel can move an end, so it does not tell
 * where the tunnel was before.
 */
function findFirstEnds(variant: BuiltVariant, name: string): Ends | null {
  for (const { steps } of variant.screens) {
    for (const step of steps) {
      if (step.kind === "tunnel" && step.name === name) {
        return step.event === "modified" ? null : step.between;
      }
    }
  }
  return null;
}

const TUNNEL_STATES = {
  none: "tunnelNone",
  established: "tunnelEstablished",
  released: "tunnelReleased",
  buffering: "tunnelBuffering",
} as const satisfies Record<TunnelState, string>;

/** The words and the symbols of the two bands (E.3.5). */
export function describeBands(
  { enter, leave, isFirst, isLast }: ScreenMoments,
  states: StatesFile | null,
  generation: Generation,
  { messages }: Translation,
): { enter: Band; leave: Band } {
  const describe = (moment: Moment, title: string): Band => ({
    title,
    displayed: findDisplayedState(moment.state, states, generation) ?? null,
    values: Object.values(moment.state).join(", "),
    tunnels: moment.tunnels.map((tunnel) => ({
      ...tunnel,
      label: `${describeTunnel(tunnel.name)}: ${messages[TUNNEL_STATES[tunnel.state]]}`,
    })),
  });
  return {
    enter: describe(enter, isFirst ? messages.bandBefore : messages.bandEnter),
    leave: describe(leave, isLast ? messages.bandAfter : messages.bandLeave),
  };
}

/** The key is the only name of a tunnel: `s1_bearer` is `S1 bearer`. */
function describeTunnel(key: string): string {
  return key.charAt(0).toUpperCase() + key.slice(1).replaceAll("_", " ");
}
