import { useTranslation } from "../ui/messages";
import { ApiProblem } from "./ApiProblem";
import { useStudioMessages } from "./studio-messages";

interface WaitingProps {
  error: unknown;
  refetch: () => Promise<unknown>;
}

/** What stands in the place of data that did not come yet. */
export function Waiting({ error, refetch }: WaitingProps) {
  const { messages } = useTranslation();
  return error ? (
    <ApiProblem error={error} onRetry={() => void refetch()} />
  ) : (
    <p role="status">{messages.loading}</p>
  );
}

interface MoreButtonProps {
  hasNextPage: boolean;
  isFetching: boolean;
  fetchNextPage: () => Promise<unknown>;
}

/** The way to the next page of a list, if there is one. */
export function MoreButton(props: MoreButtonProps) {
  const messages = useStudioMessages();
  return (
    props.hasNextPage && (
      <button
        type="button"
        disabled={props.isFetching}
        onClick={() => void props.fetchNextPage()}
      >
        {messages.more}
      </button>
    )
  );
}
