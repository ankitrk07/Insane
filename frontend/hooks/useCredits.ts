"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { CreditsInfo } from "@/lib/types";

export function useCredits(enabled: boolean = true) {
  return useQuery({
    queryKey: ["credits"],
    queryFn: () => api.get<CreditsInfo>("/api/account/credits"),
    enabled,
  });
}
