import { useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useSearchParams } from "react-router";

import type { JobView } from "../schema/api.gen";
import { readJobId } from "./TraceListPage";

/**
 * The job that this page started. The address keeps its number, so a reload
 * still shows the progress.
 */
export function usePageJob(changedKeys: readonly (readonly unknown[])[]) {
  const client = useQueryClient();
  const [parameters, setParameters] = useSearchParams();
  const [overJobId, setOverJobId] = useState<number | null>(null);
  const jobId = readJobId(parameters);
  return {
    jobId,
    isRunning: jobId !== null && jobId !== overJobId,
    start: (job: JobView) => {
      setParameters((current) => {
        const next = new URLSearchParams(current);
        next.set("job", String(job.job_id));
        return next;
      });
    },
    finish: () => {
      setOverJobId(jobId);
      for (const queryKey of changedKeys) {
        void client.invalidateQueries({ queryKey });
      }
    },
  };
}
