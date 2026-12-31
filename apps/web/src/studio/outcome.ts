// The two limits of table C7-6.
const SURE = 0.8;
export const TO_CHECK = 0.5;

export function getLevel(score: number): "sure" | "check" | "candidate" {
  if (score >= SURE) return "sure";
  return score >= TO_CHECK ? "check" : "candidate";
}

const NS_PER_US = 1_000;

/**
 * A time range that has both messages for sure. JavaScript cannot write each
 * nanosecond since 1970, and the error is below 1 µs.
 */
export function widenRange(start: number, end: number, byNs = NS_PER_US) {
  return { start: Math.max(0, start - byNs), end: end + byNs };
}
