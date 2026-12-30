import type { NewTrace, TraceClass } from "../schema/api.gen";
import { fillIn, type StudioMessages } from "./studio-messages";

/** One file of the form, and what the person says about it. */
export interface FileChoice {
  file: File;
  capturePoint: string;
  /** Milliseconds as typed. Empty lets S1 estimate the offset. */
  clockOffset: string;
}

const NS_PER_MS = 1_000_000;

export function createChoice(file: File): FileChoice {
  return { file, capturePoint: "", clockOffset: "" };
}

/** Return why the API would refuse the files, or null. */
export function findFileProblem(
  choices: readonly FileChoice[],
  messages: StudioMessages,
): string | null {
  const empty = choices.find(({ file }) => file.size === 0);
  if (empty) {
    return fillIn(messages.emptyFile, empty.file.name);
  }
  if (new Set(choices.map(({ file }) => file.name)).size !== choices.length) {
    return messages.sameName;
  }
  const offsets = new Map<string, string>();
  for (const { capturePoint, clockOffset } of choices) {
    const point = capturePoint.trim();
    if (point === "") {
      continue;
    }
    if ((offsets.get(point) ?? clockOffset) !== clockOffset) {
      return messages.onePointOneClock;
    }
    offsets.set(point, clockOffset);
  }
  return null;
}

/** Return the body of `POST /traces` for uploads in the order of the files. */
export function buildNewTrace(
  traceClass: TraceClass,
  choices: readonly FileChoice[],
  uploadIds: readonly string[],
): NewTrace {
  const offsets = choices
    .filter(({ clockOffset }) => clockOffset !== "")
    .map(({ capturePoint, clockOffset }) => [
      capturePoint.trim(),
      Math.round(Number(clockOffset) * NS_PER_MS),
    ]);
  return {
    trace_class: traceClass,
    files: choices.map(({ capturePoint }, index) => ({
      upload_id: uploadIds[index] ?? "",
      capture_point: capturePoint.trim(),
    })),
    clock_offsets_ns: Object.fromEntries(offsets) as Record<string, number>,
  };
}
