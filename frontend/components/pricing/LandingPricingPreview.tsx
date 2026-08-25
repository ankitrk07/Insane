"use client";

import { useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { Plan } from "@/lib/types";
import { PlanCard } from "./PlanCard";

export function LandingPricingPreview() {
  const router = useRouter();
  const { data: plans, isLoading, error } = useQuery({
    queryKey: ["plans"],
    queryFn: () => api.get<Plan[]>("/api/plans"),
  });

  if (isLoading) return <p className="text-center text-muted">Loading plans…</p>;
  if (error || !plans) return <p className="text-center text-muted">Couldn&apos;t load plans right now.</p>;

  return (
    <div className="grid gap-6 md:grid-cols-3">
      {plans.map((plan) => (
        <PlanCard key={plan.id} plan={plan} featured={plan.id === "growth"} onSelect={() => router.push("/pricing")} />
      ))}
    </div>
  );
}
