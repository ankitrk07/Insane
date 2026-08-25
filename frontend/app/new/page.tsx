"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Navbar } from "@/components/layout/Navbar";
import { OptionsPanel } from "@/components/upload/OptionsPanel";
import { UploadDropzone } from "@/components/upload/UploadDropzone";
import { useCredits } from "@/hooks/useCredits";
import { useUpload } from "@/hooks/useUpload";
import { clearPendingSubmission, readPendingSubmission } from "@/hooks/usePendingSubmission";
import { api, ApiError } from "@/lib/api";
import { loadRazorpayCheckout } from "@/lib/razorpay";
import { DEFAULT_OPTIONS, type Job, type ProcessingOptions } from "@/lib/types";

const LANGUAGES = [
  { code: "es", label: "Spanish" },
  { code: "fr", label: "French" },
  { code: "de", label: "German" },
  { code: "pt", label: "Portuguese" },
  { code: "hi", label: "Hindi" },
  { code: "ja", label: "Japanese" },
  { code: "ko", label: "Korean" },
  { code: "zh", label: "Mandarin Chinese" },
];

type PaymentRequiredResponse = {
  payment_required: true;
  razorpay_order: { id: string; amount: number };
  razorpay_key_id: string;
  amount_usd: number;
  detail: string;
};

export default function NewJobPage() {
  const router = useRouter();
  const { data: credits } = useCredits();
  const upload = useUpload();

  const [tab, setTab] = useState<"url" | "upload">("url");
  const [url, setUrl] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [targetLanguage, setTargetLanguage] = useState("es");
  const [options, setOptions] = useState<ProcessingOptions>(DEFAULT_OPTIONS);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [confirmingPayment, setConfirmingPayment] = useState(false);

  useEffect(() => {
    const pending = readPendingSubmission();
    if (pending?.sourceType === "url") {
      setTab("url");
      setUrl(pending.sourceUrl);
      clearPendingSubmission();
    }
  }, []);

  const canSubmit = tab === "url" ? url.trim().length > 0 : !!file;
  const outOfCredits =
    credits && credits.has_used_free_trial && credits.subscription_status !== "active" && !credits.credits_remaining;

  async function pollForNewestJob(after: string): Promise<string | null> {
    for (let i = 0; i < 8; i++) {
      await new Promise((r) => setTimeout(r, 2000));
      const jobs = await api.get<Job[]>("/api/jobs");
      const fresh = jobs.find((j) => new Date(j.created_at).getTime() > new Date(after).getTime());
      if (fresh) return fresh.id;
    }
    return null;
  }

  async function handleSubmit() {
    setSubmitting(true);
    setError(null);

    try {
      let sourceStorageKey: string | undefined;
      if (tab === "upload" && file) {
        sourceStorageKey = await upload.upload(file);
      }

      const body = {
        source_type: tab,
        source_url: tab === "url" ? url.trim() : undefined,
        source_storage_key: sourceStorageKey,
        target_language: targetLanguage,
        options_selected: options,
      };

      const job = await api.post<Job>("/api/jobs", body);
      router.push(`/jobs/${job.id}`);
    } catch (err) {
      if (err instanceof ApiError && err.status === 402 && err.body && typeof err.body === "object" && "payment_required" in err.body) {
        await handleOveragePayment(err.body as PaymentRequiredResponse);
        return;
      }
      setError(err instanceof Error ? err.message : "Something went wrong");
      setSubmitting(false);
    }
  }

  async function handleOveragePayment(payload: PaymentRequiredResponse) {
    try {
      await loadRazorpayCheckout();
      const submittedAt = new Date().toISOString();

      const razorpay = new window.Razorpay({
        key: payload.razorpay_key_id,
        order_id: payload.razorpay_order.id,
        name: "RelocAI",
        description: "One-time overage charge",
        handler: async () => {
          setConfirmingPayment(true);
          const jobId = await pollForNewestJob(submittedAt);
          setConfirmingPayment(false);
          if (jobId) router.push(`/jobs/${jobId}`);
          else setError("Payment succeeded but the job hasn't appeared yet — check your dashboard in a moment.");
        },
        modal: { ondismiss: () => setSubmitting(false) },
      });
      razorpay.open();
    } catch {
      setError("Couldn't open the payment window. Please try again.");
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen">
      <Navbar />

      <main className="mx-auto max-w-3xl px-6 py-12">
        <div className="mb-8 flex items-center justify-between">
          <h1 className="text-3xl font-bold">New localization job</h1>
          <CreditsBadge credits={credits} />
        </div>

        <div className="card mb-6 p-2">
          <div className="flex gap-1 rounded-xl bg-surface-raised p-1 text-sm">
            <button
              onClick={() => setTab("url")}
              className={`flex-1 rounded-lg py-2 font-medium ${tab === "url" ? "bg-background" : "text-muted"}`}
            >
              Paste Video URL
            </button>
            <button
              onClick={() => setTab("upload")}
              className={`flex-1 rounded-lg py-2 font-medium ${tab === "upload" ? "bg-background" : "text-muted"}`}
            >
              Upload MP4
            </button>
          </div>

          <div className="p-4">
            {tab === "url" ? (
              <input
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="https://youtube.com/watch?v=…"
                className="w-full rounded-lg border border-border bg-surface px-4 py-3 text-sm outline-none focus:border-accent-to"
              />
            ) : (
              <UploadDropzone
                file={file}
                onFileSelected={setFile}
                uploading={upload.uploading}
                progress={upload.progress}
                error={upload.error}
              />
            )}
          </div>
        </div>

        <div className="mb-6">
          <label className="mb-2 block text-sm font-medium text-muted">Target language</label>
          <select
            value={targetLanguage}
            onChange={(e) => setTargetLanguage(e.target.value)}
            className="w-full rounded-lg border border-border bg-surface px-4 py-3 text-sm outline-none focus:border-accent-to"
          >
            {LANGUAGES.map((lang) => (
              <option key={lang.code} value={lang.code}>
                {lang.label}
              </option>
            ))}
          </select>
        </div>

        <div className="mb-8">
          <label className="mb-2 block text-sm font-medium text-muted">Processing options</label>
          <OptionsPanel value={options} onChange={setOptions} />
        </div>

        {error && <p className="mb-4 text-sm text-red-400">{error}</p>}

        <button
          onClick={handleSubmit}
          disabled={!canSubmit || submitting || confirmingPayment || !!outOfCredits}
          title={outOfCredits ? "You're out of credits — choose a plan to continue" : undefined}
          className="btn-primary w-full"
        >
          {confirmingPayment
            ? "Confirming payment…"
            : submitting
              ? "Submitting…"
              : outOfCredits
                ? "Out of credits — upgrade to continue"
                : "Start processing"}
        </button>
        {outOfCredits && (
          <p className="mt-3 text-center text-sm text-muted">
            <a href="/pricing" className="text-accent-to hover:underline">
              View plans →
            </a>
          </p>
        )}
      </main>
    </div>
  );
}

function CreditsBadge({ credits }: { credits: ReturnType<typeof useCredits>["data"] }) {
  if (!credits) return null;
  if (!credits.has_used_free_trial) {
    return <span className="rounded-full bg-accent-gradient px-3 py-1 text-xs font-semibold text-white">Free trial available</span>;
  }
  return (
    <span className="rounded-full border border-border px-3 py-1 text-xs text-muted">
      {credits.credits_remaining ?? 0} credits remaining
    </span>
  );
}
