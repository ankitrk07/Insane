"use client";

import type { Plan } from "@/lib/types";

export function PlanCard({
  plan,
  featured,
  onSelect,
  loading,
}: {
  plan: Plan;
  featured?: boolean;
  onSelect: (planId: string) => void;
  loading?: boolean;
}) {
  return (
    <div
      className={`card relative flex flex-col p-8 ${featured ? "border-accent-to shadow-glow" : ""}`}
    >
      {featured && (
        <span className="absolute -top-3 left-1/2 -translate-x-1/2 rounded-full bg-accent-gradient px-3 py-1 text-xs font-semibold text-white">
          Most Popular
        </span>
      )}
      <h3 className="text-lg font-semibold">{plan.display_name}</h3>
      <p className="mt-4">
        <span className="text-4xl font-bold">${plan.monthly_price_usd}</span>
        <span className="text-muted">/mo</span>
      </p>
      <ul className="mt-6 flex-1 space-y-3 text-sm text-muted">
        <li>{plan.monthly_credits} video credits / month</li>
        {plan.overage_price_usd != null ? (
          <li>${plan.overage_price_usd} per extra video after that</li>
        ) : (
          <li>No overage — upgrade when you run out</li>
        )}
        <li>Translate, dub, lip-sync, upscale, captions</li>
      </ul>
      <button
        onClick={() => onSelect(plan.id)}
        disabled={loading}
        className={featured ? "btn-primary mt-8" : "btn-secondary mt-8"}
      >
        {loading ? "Redirecting…" : "Choose plan"}
      </button>
    </div>
  );
}
