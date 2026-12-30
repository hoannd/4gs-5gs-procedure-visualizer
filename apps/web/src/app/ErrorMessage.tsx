import { useRouteError } from "react-router";

import { LoginError } from "../data/login-error";
import { StaticFileError } from "../data/static-file-error";
import { type Messages, useTranslation } from "../ui/messages";
import { Problem } from "../ui/Problem";

/** Tell a person what is wrong and what to do (SAD-PSIM-001, B.7.6). */
export function ErrorMessage({ error }: { error: unknown }) {
  const { messages } = useTranslation();
  if (error instanceof LoginError) {
    return (
      // A new load of the page starts the login.
      <Problem
        title={messages.loginTitle}
        canReload
        reloadLabel={messages.logInAgain}
      >
        <p>{getLoginText(error, messages)}</p>
      </Problem>
    );
  }
  return (
    <Problem title={messages.problemTitle} canReload>
      <ErrorText error={error} />
    </Problem>
  );
}

function getLoginText(error: LoginError, messages: Messages): string {
  switch (error.problem) {
    case "unconfigured":
      return messages.loginUnconfigured;
    case "unreachable":
      return messages.loginUnreachable;
    case "refused":
      return messages.loginRefused;
    case "expired":
      return messages.loginExpired;
    case "no-role":
      return messages.loginNoRole;
  }
}

function ErrorText({ error }: { error: unknown }) {
  const { messages } = useTranslation();
  if (!(error instanceof StaticFileError)) {
    return <p>{messages.problemUnknown}</p>;
  }
  switch (error.problem) {
    case "unreachable":
      return <p>{messages.problemUnreachable}</p>;
    case "newer":
      return <p>{messages.problemNewer}</p>;
    case "broken":
      return (
        <p>
          {messages.problemBroken} <code>{error.path}</code>
        </p>
      );
  }
}

export function RouteError() {
  return <ErrorMessage error={useRouteError()} />;
}
