"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { Job } from "@/lib/types";

const TERMINAL_STATUSES = new Set(["awaiting_approval", "completed", "failed"]);

export function useJobPolling(jobId: string) {
  return useQuery({
    queryKey: ["job", jobId],
    queryFn: () => api.get<Job>(`/api/jobs/${jobId}`),
    refetchInterval: (query) => {
      const job = query.state.data;
      if (job && TERMINAL_STATUSES.has(job.status)) return false;
      return 4000;
    },
  });
}
