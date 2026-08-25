"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Navbar } from "@/components/layout/Navbar";
import { Footer } from "@/components/layout/Footer";
import { PlanCard } from "@/components/pricing/PlanCard";
import { createClient } from "@/lib/supabase/client";
import { api } from "@/lib/api";
import { loadRazorpayCheckout } from "@/lib/razorpay";
import type { Plan } from "@/lib/types";

type CheckoutResponse = {
  razorpay_subscription_id: string;
  razorpay_key_id: string;
  plan_id: string;
};

export default function PricingPage() {
  const router = useRouter();
  const [selecting, setSelecting] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const { data: plans, isLoading } = useQuery({
    queryKey: ["plans"],
    queryFn: () => api.get<Plan[]>("/api/plans"),
  });

  async function handleSelect(planId: string) {
    setError(null);
    const supabase = createClient();
    const {
      data: { user },
    } = await supabase.auth.getUser();

    if (!user) {
      router.push(`/signup?next=${encodeURIComponent("/pricing")}`);
      return;
    }

    setSelecting(planId);
    try {
      const checkout = await api.post<CheckoutResponse>("/api/billing/checkout", { plan_id: planId });
      await loadRazorpayCheckout();
      const razorpay = new window.Razorpay({
        key: checkout.razorpay_key_id,
        subscription_id: checkout.razorpay_subscription_id,
        name: "RelocAI",
        description: `${planId[0].toUpperCase()}${planId.slice(1)} plan`,
        handler: () => router.push("/account"),
        modal: { ondismiss: () => setSelecting(null) },
      });
      razorpay.open();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Couldn't start checkout");
      setSelecting(null);
    }
  }

  return (
    <div className="flex min-h-screen flex-col">
      <Navbar />

      <main className="flex-1">
        <section className="mx-auto max-w-5xl px-6 py-20">
          <h1 className="text-center text-4xl font-bold">Plans that scale with you</h1>
          <p className="mt-3 text-center text-muted">Cancel anytime. Credits reset every billing cycle.</p>

          {error && <p className="mt-6 text-center text-sm text-red-400">{error}</p>}

          <div className="mt-12">
            {isLoading && <p className="text-center text-muted">Loading plans…</p>}
            {plans && (
              <div className="grid gap-6 md:grid-cols-3">
                {plans.map((plan) => (
                  <PlanCard
                    key={plan.id}
                    plan={plan}
                    featured={plan.id === "growth"}
                    onSelect={handleSelect}
                    loading={selecting === plan.id}
                  />
                ))}
              </div>
            )}
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
