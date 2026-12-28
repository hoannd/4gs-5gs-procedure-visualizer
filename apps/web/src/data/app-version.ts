function parseVersion(version: string): number[] {
  return version.split(".").map(Number);
}

/** Tell whether `version` is older than `minimum`, both as `x.y.z`. */
export function isOlderVersion(version: string, minimum: string): boolean {
  const actual = parseVersion(version);
  for (const [index, wanted] of parseVersion(minimum).entries()) {
    const number = actual[index] ?? 0;
    if (number !== wanted) {
      return number < wanted;
    }
  }
  return false;
}
