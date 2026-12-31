const NANOSECONDS_PER_MILLISECOND = 1e6;

/** Nanoseconds since 1970, as UTC. */
export function formatTime(ts: number): string {
  return new Date(ts / NANOSECONDS_PER_MILLISECOND).toISOString();
}

/** JSON numbers keep these times to less than one microsecond. */
export function formatDelay(nanoseconds: number): string {
  return (nanoseconds / NANOSECONDS_PER_MILLISECOND).toFixed(1);
}
