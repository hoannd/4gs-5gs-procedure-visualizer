import { ApiError, STORAGE_FULL, TOO_MANY_REQUESTS } from "../data/api-client";
import { LoginError } from "../data/login-error";
import { type StudioMessages, useStudioMessages } from "./studio-messages";

interface ApiProblemProps {
  error: unknown;
  onRetry?: () => void;
}

/** Tell why the API did not do the work, and what the person can do. */
export function ApiProblem({ error, onRetry }: ApiProblemProps) {
  const messages = useStudioMessages();
  // The API tells in English which input is wrong.
  const detail =
    error instanceof ApiError && isInputProblem(error) ? error.message : null;
  return (
    <div className="notice" role="alert">
      <strong>{messages.refusedTitle}</strong>
      {detail === null ? (
        <p>{getText(error, messages)}</p>
      ) : (
        <p lang="en">{detail}</p>
      )}
      {onRetry && (
        <button type="button" onClick={onRetry}>
          {messages.tryAgain}
        </button>
      )}
    </div>
  );
}

function isInputProblem({ status }: ApiError): boolean {
  return (
    status !== null &&
    status >= 400 &&
    status < 500 &&
    status !== 403 &&
    status !== 404 &&
    status !== TOO_MANY_REQUESTS
  );
}

function getText(error: unknown, messages: StudioMessages): string {
  if (error instanceof LoginError) {
    return error.problem === "unreachable"
      ? messages.noAnswer
      : messages.loginOver;
  }
  if (!(error instanceof ApiError)) {
    return messages.unknownFault;
  }
  switch (error.status) {
    case null:
    case 502:
    case 503:
    case 504:
      return messages.noAnswer;
    case 403:
      return messages.noRole;
    case 404:
      return messages.notFound;
    case TOO_MANY_REQUESTS:
      return messages.tooManyRequests;
    case STORAGE_FULL:
      return messages.diskFull;
    default:
      return messages.serverFault;
  }
}
