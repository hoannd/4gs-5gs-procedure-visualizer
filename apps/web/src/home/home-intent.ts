import { NavigationType, useLocation, useNavigationType } from "react-router";

/** Why a link of Home was used. It is in the history, not in the address. */
export interface HomeIntent {
  home: "open" | "play";
}

/**
 * Return a new key when the person has just asked for this, or `null`.
 *
 * After "back", or after a reload, nobody asked: nothing plays again, and the
 * focus stays where it is.
 */
export function useHomeIntent(wanted: HomeIntent["home"]): string | null {
  const location = useLocation();
  const isNew = useNavigationType() === NavigationType.Push;
  const intent = (location.state as Partial<HomeIntent> | null)?.home;
  return isNew && intent === wanted ? location.key : null;
}
