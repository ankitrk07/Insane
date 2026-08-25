"use client";

import type { ProcessingOptions } from "@/lib/types";

const OPTIONS: { key: keyof ProcessingOptions; label: string; hint?: string }[] = [
  { key: "transcript", label: "Generate Transcript" },
  { key: "translate", label: "Translate / Localize Script" },
  { key: "dub", label: "AI Voice Dubbing" },
  { key: "lip_sync", label: "Lip-Sync to Video" },
  { key: "upscale", label: "Upscale Video Quality", hint: "Auto-suggested for sources under 720p" },
  { key: "captions", label: "Generate Captions / Subtitles" },
];

export function OptionsPanel({
  value,
  onChange,
  suggestUpscale,
}: {
  value: ProcessingOptions;
  onChange: (next: ProcessingOptions) => void;
  suggestUpscale?: boolean;
}) {
  return (
    <div className="card divide-y divide-border">
      {OPTIONS.map((opt) => (
        <label key={opt.key} className="flex cursor-pointer items-start gap-3 px-5 py-4">
          <input
            type="checkbox"
            checked={value[opt.key]}
            onChange={(e) => onChange({ ...value, [opt.key]: e.target.checked })}
            className="mt-0.5 h-4 w-4 rounded border-border bg-surface-raised text-accent-to accent-accent-to"
          />
          <span>
            <span className="block font-medium">{opt.label}</span>
            {opt.key === "upscale" && suggestUpscale && (
              <span className="mt-0.5 block text-xs text-accent-to">Suggested — source looks under 720p</span>
            )}
            {opt.hint && opt.key !== "upscale" && <span className="mt-0.5 block text-xs text-muted">{opt.hint}</span>}
          </span>
        </label>
      ))}
    </div>
  );
}
