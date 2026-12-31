import { LoginError } from "../data/login-error";
import { StaticFileError } from "../data/static-file-error";
import { useTranslation } from "../ui/messages";

/** One file is absent. The rest of the popup still works. */
export function FileProblem({ error }: { error: Error | null }) {
  const { messages } = useTranslation();
  if (error === null) {
    return <p role="status">{messages.loading}</p>;
  }
  if (error instanceof LoginError && error.problem !== "unreachable") {
    return (
      <p role="alert">
        {messages.loginExpired}{" "}
        <button
          type="button"
          onClick={() => {
            // The address keeps the step, so the login comes back to it.
            window.location.reload();
          }}
        >
          {messages.logInAgain}
        </button>
      </p>
    );
  }
  if (error instanceof LoginError) {
    return <p role="alert">{messages.loginUnreachable}</p>;
  }
  if (!(error instanceof StaticFileError)) {
    return <p role="alert">{messages.problemUnknown}</p>;
  }
  return error.problem === "unreachable" ? (
    <p role="alert">{messages.problemUnreachable}</p>
  ) : (
    <p role="alert">
      {messages.problemBroken} <code>{error.path}</code>
    </p>
  );
}
