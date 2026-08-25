import type { JobStep } from "@/lib/types";
import { PIPELINE_STEP_LABELS } from "@/lib/types";

function StepIcon({ status }: { status: JobStep["status"] }) {
  if (status === "completed") {
    return (
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-accent-gradient text-white">
        <svg viewBox="0 0 20 20" fill="currentColor" className="h-4 w-4">
          <path
            fillRule="evenodd"
            d="M16.7 5.3a1 1 0 010 1.4l-7.5 7.5a1 1 0 01-1.4 0l-3.5-3.5a1 1 0 111.4-1.4l2.8 2.8 6.8-6.8a1 1 0 011.4 0z"
            clipRule="evenodd"
          />
        </svg>
      </div>
    );
  }
  if (status === "in_progress") {
    return (
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 border-accent-to">
        <div className="h-2.5 w-2.5 animate-pulse rounded-full bg-accent-to" />
      </div>
    );
  }
  if (status === "failed") {
    return (
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-red-500/20 text-red-400">
        <svg viewBox="0 0 20 20" fill="currentColor" className="h-4 w-4">
          <path
            fillRule="evenodd"
            d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 10-2 0v4a1 1 0 102 0V6zm-1 8a1 1 0 100-2 1 1 0 000 2z"
            clipRule="evenodd"
          />
        </svg>
      </div>
    );
  }
  if (status === "skipped") {
    return <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-border text-muted">–</div>;
  }
  return <div className="h-8 w-8 shrink-0 rounded-full border border-border" />;
}

export function ProgressTracker({ steps }: { steps: JobStep[] }) {
  const ordered = [...steps].sort((a, b) => a.step_order - b.step_order);

  return (
    <ol className="space-y-1">
      {ordered.map((step, i) => (
        <li key={step.id} className="flex gap-4">
          <div className="flex flex-col items-center">
            <StepIcon status={step.status} />
            {i < ordered.length - 1 && (
              <div className={`w-px flex-1 ${step.status === "completed" ? "bg-accent-to" : "bg-border"}`} style={{ minHeight: 24 }} />
            )}
          </div>
          <div className="pb-6">
            <p
              className={`font-medium ${
                step.status === "skipped"
                  ? "text-muted line-through"
                  : step.status === "pending"
                    ? "text-muted"
                    : "text-foreground"
              }`}
            >
              {PIPELINE_STEP_LABELS[step.step_name] ?? step.step_name}
            </p>
            {step.status === "failed" && step.error_log && <p className="mt-1 text-sm text-red-400">{step.error_log}</p>}
            {step.status === "skipped" && <p className="mt-1 text-xs text-muted">Not selected for this job</p>}
          </div>
        </li>
      ))}
    </ol>
  );
}
