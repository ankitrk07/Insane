"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { createClient } from "@/lib/supabase/client";
import { savePendingSubmission } from "@/hooks/usePendingSubmission";

export function HeroSourceInput() {
  const router = useRouter();
  const [tab, setTab] = useState<"url" | "upload">("url");
  const [url, setUrl] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleContinue() {
    setSubmitting(true);
    const supabase = createClient();
    const {
      data: { user },
    } = await supabase.auth.getUser();

    if (tab === "url" && url.trim()) {
      savePendingSubmission({ sourceType: "url", sourceUrl: url.trim() });
    }

    router.push(user ? "/new" : "/signup");
  }

  return (
    <div className="card mx-auto w-full max-w-xl p-2 shadow-glow">
      <div className="flex gap-1 rounded-xl bg-surface-raised p-1 text-sm">
        <button
          onClick={() => setTab("url")}
          className={`flex-1 rounded-lg py-2 font-medium transition-colors ${tab === "url" ? "bg-background" : "text-muted"}`}
        >
          Paste Video URL
        </button>
        <button
          onClick={() => setTab("upload")}
          className={`flex-1 rounded-lg py-2 font-medium transition-colors ${tab === "upload" ? "bg-background" : "text-muted"}`}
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
          <p className="rounded-lg border border-dashed border-border px-4 py-6 text-center text-sm text-muted">
            You&apos;ll pick your file on the next step
          </p>
        )}

        <button onClick={handleContinue} disabled={submitting} className="btn-primary mt-4 w-full">
          Get Your Free 5-Minute Demo — No Credit Card Required
        </button>
      </div>
    </div>
  );
}
