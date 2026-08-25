"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect } from "react";
import { Navbar } from "@/components/layout/Navbar";
import { ProgressTracker } from "@/components/jobs/ProgressTracker";
import { useJobPolling } from "@/hooks/useJobPolling";

const READY_STATUSES = new Set(["awaiting_approval", "completed"]);

function estimateRemaining(job: { steps: { status: string }[] }): string | null {
  const total = job.steps.length;
  const done = job.steps.filter((s) => s.status === "completed" || s.status === "skipped").length;
  if (done === 0 || done === total) return null;
  const remainingSteps = total - done;
  const roughSecondsPerStep = 25; // stub-phase steps are near-instant; this is a placeholder cadence for real tools
  const minutes = Math.max(1, Math.round((remainingSteps * roughSecondsPerStep) / 60));
  return `~${minutes} min remaining`;
}

export default function JobStatusPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const { data: job, isLoading, error } = useJobPolling(params.id);

  useEffect(() => {
    if (job && READY_STATUSES.has(job.status)) {
      router.replace(`/jobs/${job.id}/preview`);
    }
  }, [job, router]);

  return (
    <div className="min-h-screen">
      <Navbar />
      <main className="mx-auto max-w-2xl px-6 py-12">
        <h1 className="mb-2 text-3xl font-bold">Processing your video</h1>
        <p className="mb-10 text-muted">This page updates automatically — no need to refresh.</p>

        {isLoading && <p className="text-muted">Loading job…</p>}
        {error && <p className="text-red-400">Couldn&apos;t load this job. It may not exist or belong to you.</p>}

        {job && (
          <div className="card p-8">
            {job.status !== "failed" && (
              <p className="mb-6 text-sm text-muted">{estimateRemaining(job) ?? "Getting started…"}</p>
            )}

            <ProgressTracker steps={job.steps} />

            {job.status === "failed" && (
              <div className="mt-6 rounded-xl border border-red-500/30 bg-red-500/5 p-4">
                <p className="font-medium text-red-400">This job failed</p>
                <p className="mt-1 text-sm text-muted">{job.error_message}</p>
                <div className="mt-4 flex gap-3">
                  <Link href="/new" className="btn-secondary !px-4 !py-2 text-sm">
                    Start a new job
                  </Link>
                  <a href="mailto:support@relocai.app" className="btn-secondary !px-4 !py-2 text-sm">
                    Contact support
                  </a>
                </div>
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
