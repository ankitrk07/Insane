"use client";

import Link from "next/link";
import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Navbar } from "@/components/layout/Navbar";
import { useCredits } from "@/hooks/useCredits";
import { api } from "@/lib/api";
import type { CreditTransaction, JobListItem } from "@/lib/types";

export default function AccountPage() {
  const queryClient = useQueryClient();
  const { data: credits } = useCredits();
  const [canceling, setCanceling] = useState(false);

  const { data: jobs } = useQuery({
    queryKey: ["jobs"],
    queryFn: () => api.get<JobListItem[]>("/api/jobs"),
  });

  const { data: history } = useQuery({
    queryKey: ["credit-history"],
    queryFn: () => api.get<CreditTransaction[]>("/api/account/history"),
  });

  async function handleCancel() {
    if (!confirm("Cancel your subscription? You'll keep access until the current period ends.")) return;
    setCanceling(true);
    try {
      await api.post("/api/billing/cancel");
      await queryClient.invalidateQueries({ queryKey: ["credits"] });
    } finally {
      setCanceling(false);
    }
  }

  return (
    <div className="min-h-screen">
      <Navbar />
      <main className="mx-auto max-w-4xl px-6 py-12">
        <h1 className="mb-8 text-3xl font-bold">Account</h1>

        <section className="card mb-10 p-8">
          <h2 className="font-semibold">Plan &amp; credits</h2>
          {credits ? (
            <div className="mt-4 grid gap-6 sm:grid-cols-3">
              <div>
                <p className="text-xs text-muted">Current plan</p>
                <p className="mt-1 text-lg font-medium">{credits.plan_display_name ?? "No active plan"}</p>
              </div>
              <div>
                <p className="text-xs text-muted">Credits remaining</p>
                <p className="mt-1 text-lg font-medium">{credits.credits_remaining ?? "—"}</p>
              </div>
              <div>
                <p className="text-xs text-muted">Renews</p>
                <p className="mt-1 text-lg font-medium">
                  {credits.current_period_end ? new Date(credits.current_period_end).toLocaleDateString() : "—"}
                </p>
              </div>
            </div>
          ) : (
            <p className="mt-4 text-muted">Loading…</p>
          )}

          <div className="mt-6 flex gap-3">
            <Link href="/pricing" className="btn-secondary !px-4 !py-2 text-sm">
              Upgrade / downgrade
            </Link>
            {credits?.subscription_status === "active" && (
              <button onClick={handleCancel} disabled={canceling} className="btn-secondary !px-4 !py-2 text-sm">
                {canceling ? "Canceling…" : "Cancel subscription"}
              </button>
            )}
          </div>
        </section>

        <section className="card mb-10 overflow-hidden">
          <h2 className="p-6 pb-0 font-semibold">Job history</h2>
          <div className="overflow-x-auto">
            <table className="mt-4 w-full text-left text-sm">
              <thead className="text-xs uppercase text-muted">
                <tr>
                  <th className="px-6 py-3">Submitted</th>
                  <th className="px-6 py-3">Source</th>
                  <th className="px-6 py-3">Language</th>
                  <th className="px-6 py-3">Status</th>
                  <th className="px-6 py-3"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {(jobs ?? []).map((job) => (
                  <tr key={job.id}>
                    <td className="px-6 py-4">{new Date(job.created_at).toLocaleDateString()}</td>
                    <td className="px-6 py-4 capitalize">{job.source_type}</td>
                    <td className="px-6 py-4">{job.target_language ?? "—"}</td>
                    <td className="px-6 py-4 capitalize">{job.status.replace(/_/g, " ")}</td>
                    <td className="px-6 py-4 text-right">
                      <Link href={`/jobs/${job.id}`} className="text-accent-to hover:underline">
                        View
                      </Link>
                    </td>
                  </tr>
                ))}
                {jobs && jobs.length === 0 && (
                  <tr>
                    <td colSpan={5} className="px-6 py-8 text-center text-muted">
                      No jobs yet.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        <section className="card overflow-hidden">
          <h2 className="p-6 pb-0 font-semibold">Credit transactions</h2>
          <div className="overflow-x-auto">
            <table className="mt-4 w-full text-left text-sm">
              <thead className="text-xs uppercase text-muted">
                <tr>
                  <th className="px-6 py-3">Date</th>
                  <th className="px-6 py-3">Reason</th>
                  <th className="px-6 py-3">Amount</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {(history ?? []).map((tx) => (
                  <tr key={tx.id}>
                    <td className="px-6 py-4">{new Date(tx.created_at).toLocaleDateString()}</td>
                    <td className="px-6 py-4 capitalize">{tx.reason.replace(/_/g, " ")}</td>
                    <td className={`px-6 py-4 ${tx.amount < 0 ? "text-red-400" : "text-emerald-400"}`}>
                      {tx.amount > 0 ? `+${tx.amount}` : tx.amount}
                    </td>
                  </tr>
                ))}
                {history && history.length === 0 && (
                  <tr>
                    <td colSpan={3} className="px-6 py-8 text-center text-muted">
                      No transactions yet.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      </main>
    </div>
  );
}
