/** The tabs in their fixed order (E.4.1). The names are those of the link. */
export const TABS = ["decoded", "hex", "spec"] as const;
export type Tab = (typeof TABS)[number];

export type TabAvailability = Readonly<Record<Tab, boolean>>;

/** The tab of the link, or the one that figure E4-4 chooses. */
export function chooseTab(
  wanted: string | null,
  available: TabAvailability,
): Tab {
  const tab = TABS.find((item) => item === wanted);
  if (tab && available[tab]) {
    return tab;
  }
  return available.decoded ? "decoded" : "spec";
}

/**
 * Name the open message in the link, or the main one of the step with `null`.
 * A node belongs to one message, so it goes.
 */
export function setMessage(
  search: URLSearchParams,
  messageKey: string | null,
): URLSearchParams {
  search.delete("ie");
  if (messageKey === null) {
    search.delete("msg");
  } else {
    search.set("msg", messageKey);
  }
  return search;
}

/**
 * The link to a step, or to no step. The tab stays, so that a person can
 * read the same tab of one message after the other. The message and its node
 * belong to the old step, so they go.
 */
export function makeStepSearch(
  current: URLSearchParams,
  stepId: string | null,
): { search: string } {
  const search = new URLSearchParams(current);
  setMessage(search, null);
  if (stepId === null) {
    search.delete("step");
    search.delete("tab");
  } else {
    search.set("step", stepId);
  }
  return { search: search.toString() };
}

/**
 * The link to another pack, or to the default one with `null`. The step and
 * the tab stay. The message and its node belong to the old pack, so they go.
 */
export function makePackSearch(
  current: URLSearchParams,
  packId: string | null,
): { search: string } {
  const search = new URLSearchParams(current);
  setMessage(search, null);
  if (packId === null) {
    search.delete("pack");
  } else {
    search.set("pack", packId);
  }
  return { search: search.toString() };
}

/** Where the Viewer shows a step, for the links that a person sends. */
export interface StepAddress {
  /** Such as `/s/4g/3a/main`. */
  pathname: string;
  /** The id in its screen, such as `s2`. */
  step: string;
  /** The open pack, if the Viewer can open it too. */
  pack: string | null;
  contentRev: string;
}

/** The link that always shows the newest content and evidence (B.7.5). */
export function makeShortLink({ pathname, step }: StepAddress) {
  return { pathname, search: new URLSearchParams({ step }).toString() };
}

/** The link that shows what this person sees now (B.7.5). */
export function makeFullLink(
  address: StepAddress,
  tab: Tab,
  /** `null` for the main message of the step. */
  messageKey: string | null,
  node: string | null,
) {
  const search = new URLSearchParams({ step: address.step });
  if (address.pack !== null) {
    search.set("pack", address.pack);
  }
  if (messageKey !== null) {
    search.set("msg", messageKey);
  }
  search.set("tab", tab);
  if (node !== null) {
    search.set("ie", node);
  }
  search.set("rev", address.contentRev);
  return { pathname: address.pathname, search: search.toString() };
}
