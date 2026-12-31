import type { TraceView } from "../schema/api.gen";
import type { Language } from "../ui/messages";
import { usePreferences } from "../ui/preferences";

const LOCALES: Record<Language, string> = { vi: "vi-VN", en: "en-GB" };
const NS_PER_MS = 1_000_000;

export interface Formats {
  number: (value: number) => string;
  /** A size in the largest unit that fits. */
  size: (bytes: number) => string;
  /** A time of the trace, in nanoseconds since 1970. */
  traceTime: (ns: number) => string;
  /** A time of the server, as ISO 8601. */
  time: (iso: string) => string;
  /** Milliseconds with a sign. */
  offset: (ns: number) => string;
  /** How long something takes, in milliseconds or seconds. */
  duration: (ns: number) => string;
  /** A time of day of the trace, with milliseconds. */
  clock: (ns: number) => string;
  /** A share of 1, such as a confidence. */
  score: (value: number) => string;
}

function createFormats(locale: string): Formats {
  const number = new Intl.NumberFormat(locale);
  const decimal = new Intl.NumberFormat(locale, { maximumFractionDigits: 1 });
  const offset = new Intl.NumberFormat(locale, {
    maximumFractionDigits: 3,
    signDisplay: "exceptZero",
  });
  const time = new Intl.DateTimeFormat(locale, {
    dateStyle: "medium",
    timeStyle: "medium",
  });
  const clock = new Intl.DateTimeFormat(locale, {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    fractionalSecondDigits: 3,
  });
  const score = new Intl.NumberFormat(locale, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  return {
    number: (value) => number.format(value),
    size: (bytes) => {
      const units = ["B", "KB", "MB", "GB"];
      let value = bytes;
      let unit = 0;
      while (value >= 1000 && unit < units.length - 1) {
        value /= 1000;
        unit += 1;
      }
      return `${decimal.format(value)} ${units[unit] ?? ""}`;
    },
    // A number of JavaScript is not exact here, but the error is below 1 µs.
    traceTime: (ns) => time.format(ns / NS_PER_MS),
    time: (iso) => time.format(new Date(iso)),
    offset: (ns) => offset.format(ns / NS_PER_MS),
    duration: (ns) =>
      ns < 1000 * NS_PER_MS
        ? `${decimal.format(ns / NS_PER_MS)} ms`
        : `${decimal.format(ns / NS_PER_MS / 1000)} s`,
    clock: (ns) => clock.format(ns / NS_PER_MS),
    score: (value) => score.format(value),
  };
}

const FORMATS: Record<Language, Formats> = {
  vi: createFormats(LOCALES.vi),
  en: createFormats(LOCALES.en),
};

export function useFormats(): Formats {
  return FORMATS[usePreferences((state) => state.language)];
}

/** Return the first characters of an ID, which are enough for a person. */
export function shortenId(id: string): string {
  return id.replace(/^[a-z0-9]+:/, "").slice(0, 12);
}

/** Return the name of a person of the trace, as the other fields have IDs. */
export function findName(trace: TraceView, subject: string): string {
  const person = trace.people.find((item) => item.subject === subject);
  return person?.name ?? subject;
}
