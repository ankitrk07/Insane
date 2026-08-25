"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { Navbar } from "@/components/layout/Navbar";
import { WatermarkedPlayer } from "@/components/jobs/WatermarkedPlayer";
import { useJobPolling } from "@/hooks/useJobPolling";
import { api, ApiError } from "@/lib/api";
import { PIPELINE_STEP_LABELS } from "@/lib/types";

const ADDABLE_STEPS: { step: string; option: string; label: string }[] = [
  { step: "enhancing", option: "upscale", label: "Upscale video quality" },
  { step: "transcribing", option: "transcript", label: "Generate transcript" },
  { step: "translating", option: "translate", label: "Translate script" },
  { step: "dubbing", option: "dub", label: "AI voice dubbing" },
  { step: "lip_syncing", option: "lip_sync", label: "Lip-sync to video" },
];

export default function JobPreviewPage() {
  const params = useParams<{ id: string }>();
  const queryClient = useQueryClient();
  const { data: job, isLoading } = useJobPolling(params.id);

  const [addingStep, setAddingStep] = useState<string | null>(null);
  const [downloadError, setDownloadError] = useState<string | null>(null);
  const [downloading, setDownloading] = useState(false);

  async function handleAddStep(step: string) {
    setAddingStep(step);
    try {
      await api.post(`/api/jobs/${params.id}/add-step`, { step_name: step });
      await queryClient.invalidateQueries({ queryKey: ["job", params.id] });
    } finally {
      setAddingStep(null);
    }
  }

  async function handleDownload() {
    setDownloading(true);
    setDownloadError(null);
    try {
      const res = await api.get<{ download_url: string }>(`/api/jobs/${params.id}/download`);
      window.open(res.download_url, "_blank");
    } catch (err) {
      setDownloadError(err instanceof ApiError ? err.message : "Couldn't start the download");
    } finally {
      setDownloading(false);
    }
  }

  if (isLoading || !job) {
    return (
      <div className="min-h-screen">
        <Navbar />
        <main className="mx-auto max-w-5xl px-6 py-12 text-muted">Loading…</main>
      </div>
    );
  }

  const alreadySelectedSteps = new Set(job.steps.filter((s) => s.status !== "pending").map((s) => s.step_name));
  const addable = ADDABLE_STEPS.filter((s) => !alreadySelectedSteps.has(s.step) || job.steps.find((js) => js.step_name === s.step)?.status === "skipped");

  return (
    <div className="min-h-screen">
      <Navbar />
      <main className="mx-auto max-w-5xl px-6 py-12">
        <h1 className="mb-8 text-3xl font-bold">Your video is ready to preview</h1>

        <div className="grid gap-8 md:grid-cols-[1fr_320px]">
          <div>
            <WatermarkedPlayer src={job.preview_url} showWatermark={job.is_free_trial} />

            <div className="mt-6 flex items-center gap-3">
              {job.is_free_trial ? (
                <Link href="/pricing" className="btn-primary">
                  Choose a plan to download
                </Link>
              ) : (
                <button onClick={handleDownload} disabled={downloading} className="btn-primary">
                  {downloading ? "Preparing download…" : "Approve & Download"}
                </button>
              )}
              {downloadError && <p className="text-sm text-red-400">{downloadError}</p>}
            </div>
            {job.is_free_trial && (
              <p className="mt-2 text-sm text-muted">Downloads are disabled on free-trial videos.</p>
            )}
          </div>

          <aside className="card h-fit p-6">
            <h2 className="font-semibold">Something missing?</h2>
            <p className="mt-1 text-sm text-muted">Add a processing step and we&apos;ll re-run just what&apos;s needed.</p>

            <div className="mt-4 space-y-2">
              {addable.length === 0 && <p className="text-sm text-muted">Every available step is already included.</p>}
              {addable.map((item) => (
                <button
                  key={item.step}
                  onClick={() => handleAddStep(item.step)}
                  disabled={addingStep !== null}
                  className="btn-secondary w-full !justify-between !px-4 !py-2 text-sm"
                >
                  <span>{PIPELINE_STEP_LABELS[item.step] ?? item.label}</span>
                  <span>{addingStep === item.step ? "Adding…" : "+"}</span>
                </button>
              ))}
            </div>
          </aside>
        </div>
      </main>
    </div>
  );
}
