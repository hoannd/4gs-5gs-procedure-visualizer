import { useRouteError } from "react-router";

import { StaticFileError } from "../data/static-file-error";
import { useTranslation } from "../ui/messages";
import { Problem } from "../ui/Problem";

/** Tell a person what is wrong and what to do (SAD-PSIM-001, B.7.6). */
export function ErrorMessage({ error }: { error: unknown }) {
  const { messages } = useTranslation();
  return (
    <Problem title={messages.problemTitle} canReload>
      <ErrorText error={error} />
    </Problem>
  );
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
