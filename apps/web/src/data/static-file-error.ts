/**
 * Why a file cannot be shown (SAD-PSIM-001, B.7.6 and E.1.3):
 * - `unreachable`: there is no network, or the server does not work;
 * - `broken`: the file is absent, or it is not the JSON of its contract;
 * - `newer`: this application is too old for the file.
 */
export type StaticFileProblem = "unreachable" | "broken" | "newer";

export class StaticFileError extends Error {
  readonly problem: StaticFileProblem;
  readonly path: string;

  constructor(
    problem: StaticFileProblem,
    path: string,
    options?: ErrorOptions,
  ) {
    super(`${path}: ${problem}`, options);
    this.name = "StaticFileError";
    this.problem = problem;
    this.path = path;
  }
}
