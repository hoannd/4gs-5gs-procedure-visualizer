import { useSyncExternalStore } from "react";

/** Here the popup covers the page (E.4.1), and two diagrams do not fit. */
export const NARROW_WINDOW = "(width < 60rem)";

/** Whether the window fits a CSS media query now. */
export function useMediaQuery(query: string): boolean {
  return useSyncExternalStore(
    (onChange) => {
      const list = window.matchMedia(query);
      list.addEventListener("change", onChange);
      return () => {
        list.removeEventListener("change", onChange);
      };
    },
    () => window.matchMedia(query).matches,
  );
}
