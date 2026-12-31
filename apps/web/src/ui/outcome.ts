export const OUTCOME_CLASSES = [
  "success",
  "failure",
  "late",
  "timeout",
  "incomplete",
] as const;
export type OutcomeClass = (typeof OUTCOME_CLASSES)[number];

/** The words of the five classes. The Viewer and Studio share them. */
export const OUTCOME_WORDS = {
  vi: {
    outcomesuccess: "thành công",
    outcomefailure: "thất bại",
    outcomelate: "đến muộn",
    outcometimeout: "hết giờ chờ",
    outcomeincomplete: "chưa hoàn chỉnh",
  },
  en: {
    outcomesuccess: "success",
    outcomefailure: "failure",
    outcomelate: "late",
    outcometimeout: "timeout",
    outcomeincomplete: "incomplete",
  },
} as const;
type OutcomeWords = Record<`outcome${OutcomeClass}`, string>;

/** The two parts of `failure::cause-22` (SAD-PSIM-001, C.7.8). */
export function parseOutcome(outcome: string): {
  name: string;
  /** `null` when the class is not in table C7-9. */
  outcomeClass: OutcomeClass | null;
  /** Why, as a code. Empty when there is nothing to tell. */
  reason: string;
} {
  const [name = "", reason = ""] = outcome.split("::");
  return {
    name,
    outcomeClass: OUTCOME_CLASSES.find((item) => item === name) ?? null,
    reason: reason === "normal" ? "" : reason,
  };
}

/** Write an outcome such as `failure::cause-22` in words. */
export function describeOutcome(
  outcome: string,
  messages: OutcomeWords,
): string {
  const { name, outcomeClass, reason } = parseOutcome(outcome);
  const words = outcomeClass ? messages[`outcome${outcomeClass}`] : name;
  return reason === "" ? words : `${words}: ${reason}`;
}
