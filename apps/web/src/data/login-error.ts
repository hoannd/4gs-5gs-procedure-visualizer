/**
 * Why a person has no login (SAD-PSIM-001, G.1.2):
 * - `unconfigured`: the server asks for a login, but it has no OIDC server;
 * - `unreachable`: the OIDC server or the API gives no answer;
 * - `refused`: the OIDC server did not accept the login;
 * - `expired`: the login is over;
 * - `no-role`: the person is known, but has no role of PSIM.
 */
export type LoginProblem =
  "unconfigured" | "unreachable" | "refused" | "expired" | "no-role";

export class LoginError extends Error {
  readonly problem: LoginProblem;

  constructor(problem: LoginProblem, options?: ErrorOptions) {
    super(`login: ${problem}`, options);
    this.name = "LoginError";
    this.problem = problem;
  }
}
