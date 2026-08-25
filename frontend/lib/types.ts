export type ProcessingOptions = {
  transcript: boolean;
  translate: boolean;
  dub: boolean;
  lip_sync: boolean;
  upscale: boolean;
  captions: boolean;
};

export const DEFAULT_OPTIONS: ProcessingOptions = {
  transcript: true,
  translate: true,
  dub: true,
  lip_sync: true,
  upscale: false,
  captions: false,
};

export type JobStatus =
  | "queued"
  | "downloading"
  | "enhancing"
  | "extracting_audio"
  | "transcribing"
  | "translating"
  | "dubbing"
  | "reassembling_audio"
  | "lip_syncing"
  | "rendering"
  | "preview_ready"
  | "awaiting_approval"
  | "finalizing"
  | "completed"
  | "failed";

export type StepStatus = "pending" | "in_progress" | "completed" | "skipped" | "failed";

export type JobStep = {
  id: string;
  step_name: string;
  step_order: number;
  status: StepStatus;
  started_at: string | null;
  completed_at: string | null;
  error_log: string | null;
};

export type Job = {
  id: string;
  user_id: string;
  is_free_trial: boolean;
  source_type: "url" | "upload";
  source_url: string | null;
  source_storage_key: string | null;
  target_language: string | null;
  options_selected: ProcessingOptions;
  status: JobStatus;
  error_message: string | null;
  credits_charged: number | null;
  created_at: string;
  completed_at: string | null;
  steps: JobStep[];
  preview_url: string | null;
};

export type JobListItem = Pick<
  Job,
  "id" | "is_free_trial" | "source_type" | "target_language" | "status" | "created_at" | "completed_at"
>;

export type Plan = {
  id: string;
  display_name: string;
  monthly_price_usd: number;
  monthly_credits: number;
  overage_price_usd: number | null;
};

export type CreditsInfo = {
  has_used_free_trial: boolean;
  plan_id: string | null;
  plan_display_name: string | null;
  credits_remaining: number | null;
  subscription_status: string | null;
  current_period_end: string | null;
};

export type CreditTransaction = {
  id: string;
  job_id: string | null;
  amount: number;
  reason: string;
  created_at: string;
};

export const PIPELINE_STEP_LABELS: Record<string, string> = {
  downloading: "Downloading Source",
  enhancing: "Enhancing Video",
  extracting_audio: "Extracting Audio",
  transcribing: "Transcribing",
  translating: "Translating",
  dubbing: "Dubbing",
  reassembling_audio: "Reassembling Audio",
  lip_syncing: "Lip-Syncing",
  rendering: "Rendering",
  preview_ready: "Generating Preview",
};
