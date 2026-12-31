import type { BuiltScreen } from "../schema/built-content-1.gen";
import type { PackBinding } from "../schema/evidence-pack-1.gen";
import type { Messages, Translation } from "../ui/messages";

/** The codes of table E4-6. A code can have a parameter after a colon. */
const REASON_MESSAGES: ReadonlyMap<string, keyof Messages> = new Map([
  ["no_evidence", "reasonNoEvidence"],
  ["not_observable", "reasonNotObservable"],
  ["interface_missing", "reasonInterfaceMissing"],
  ["not_found", "reasonNotFound"],
  ["same_node", "reasonSameNode"],
  ["ciphered_not_assigned", "reasonNotAssigned"],
  ["role_conflict", "reasonRoleConflict"],
  ["nas_no_key", "reasonNASNoKey"],
  ["nas_verify_failed", "reasonNASVerifyFailed"],
  ["nas_fragmented", "reasonNASFragmented"],
  ["nas_no_context", "reasonNASNoContext"],
  ["nas_partly_ciphered", "reasonNASPartlyCiphered"],
  ["tls_no_secret", "reasonTLSNoSecret"],
  ["tls_no_handshake", "reasonTLSNoHandshake"],
  ["tls_no_client_hello", "reasonTLSNoClientHello"],
  ["tls_verify_failed", "reasonTLSVerifyFailed"],
]);

/** Why a step has no message that a person can read. */
export interface StepReason {
  text: string;
  /** The trace has the interface, so the message can be really absent. */
  isNoteworthy: boolean;
}

/** The sentence of table E4-6 for a step, or `null` when it needs none. */
export function describeReason(
  isObservable: boolean,
  screen: BuiltScreen,
  binding: PackBinding | undefined,
  hasPack: boolean,
  messages: Translation["messages"],
): StepReason | null {
  const reason = hasPack
    ? binding?.reason
    : // A trace of the core never has this message, so do not promise one.
      isObservable
      ? "no_evidence"
      : "not_observable";
  if (!reason) {
    return null;
  }
  const [code = "", parameter = ""] = reason.split(/:(.*)/s);
  const message = REASON_MESSAGES.get(code);
  if (message === undefined) {
    // A reviewer can write the reason in their own words.
    return { text: reason, isNoteworthy: false };
  }
  const label =
    screen.lifelines.find((item) => item.key === parameter)?.label ?? parameter;
  return {
    text: messages[message].replace("{}", () => label).trim(),
    isNoteworthy: code === "not_found",
  };
}
