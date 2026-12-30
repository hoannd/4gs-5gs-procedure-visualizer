import { useQuery } from "@tanstack/react-query";
import { type ReactNode, useEffect, useEffectEvent } from "react";

import type { ApiClient } from "../data/api-client";
import { isChainOver, readJobChain } from "../data/studio-api";
import type { JobView, Stage } from "../schema/api.gen";
import { ApiProblem } from "./ApiProblem";
import { useStudioMessages } from "./studio-messages";

const POLL_MS = 1_500;

interface JobProgressProps {
  api: ApiClient;
  /** The first job. Each one names the next. */
  jobId: number;
  /** The stages that the first job leads to, in their order. */
  stages: readonly Stage[];
  onOver: (chain: readonly JobView[]) => void;
  children?: (chain: readonly JobView[]) => ReactNode;
}

/** Show the stages while they run. The page asks again until all are over. */
export function JobProgress({
  api,
  jobId,
  stages,
  onOver,
  children,
}: JobProgressProps) {
  const messages = useStudioMessages();
  const {
    data: chain,
    error,
    refetch,
  } = useQuery<JobView[]>({
    queryKey: ["job-chain", jobId],
    queryFn: ({ client, queryKey }) =>
      readJobChain(api, jobId, client.getQueryData(queryKey) ?? []),
    refetchInterval: ({ state }) =>
      state.data && isChainOver(state.data) ? false : POLL_MS,
    // A worker needs minutes for a large trace, and nobody has to look.
    refetchIntervalInBackground: true,
  });
  const isOver = chain !== undefined && isChainOver(chain);
  const tellOver = useEffectEvent(() => {
    if (chain) onOver(chain);
  });
  useEffect(() => {
    if (isOver) tellOver();
  }, [isOver, jobId]);

  // One lost answer is no news, because the next question comes soon.
  if (chain === undefined) {
    return error ? (
      <ApiProblem error={error} onRetry={() => void refetch()} />
    ) : null;
  }
  const failure = chain.at(-1)?.error;
  return (
    <section className="job" aria-label={messages.jobTitle}>
      <h2>{messages.jobTitle}</h2>
      <ol>
        {stages.map((stage) => {
          const job = chain.find((item) => item.stage === stage);
          const state = job?.state ?? "next";
          return (
            <li key={stage} data-state={state}>
              <span>{messages[`stage${stage}`]}</span>
              <span className="job-state">{messages[`job${state}`]}</span>
            </li>
          );
        })}
      </ol>
      {failure && (
        <div className="notice" role="alert">
          <strong>{messages.refusedTitle}</strong>
          <p lang="en">{failure.detail}</p>
        </div>
      )}
      <div role="status">{isOver && !failure && children?.(chain)}</div>
    </section>
  );
}
